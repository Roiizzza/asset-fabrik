"""Stufe 2-5 fuer EIN Asset: Bilder -> Bauen (TRELLIS oder Blender-Skript) -> QA -> 2 KI-Pruefdurchlaeufe mit Korrekturen.

Ergebnis in out/<id>/ :  model.glb, model.fbx, preview.webp, concept.webp?, script.py, meta.json, status.json
Der Prozess endet immer mit Exit-Code 0; Erfolg/Misserfolg steht in status.json.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

from dataclasses import dataclass, field

from PIL import Image

from common import PIPELINE, QUEUE_PENDING, cfg, now_iso, read_json, write_json
import nvidia_client
from nvidia_client import BudgetExceeded, chat, extract_code, extract_json, generate_image, generate_trellis, working_image_models
from review import describe_concept, feedback_text, review_asset
from qa import check_outputs, check_script

SECRET_ENV = ("NVIDIA_API_KEY", "OPENROUTER_API_KEY", "GITHUB_TOKEN", "GH_TOKEN")


def blender_cmd() -> list[str]:
    exe = os.environ.get("BLENDER") or shutil.which("blender")
    if exe:
        return [exe, "-b", "--factory-startup", "--python", str(PIPELINE / "blender_build.py"), "--"]
    try:
        import bpy  # noqa: F401
    except ImportError as e:
        raise RuntimeError("Weder Blender noch das bpy-Modul gefunden") from e
    return [sys.executable, str(PIPELINE / "blender_build.py"), "--"]


def run_blender(script: Path | None, spec_path: Path, texdir: Path, work: Path, preview_size: int, extra: list[str] | None = None) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in SECRET_ENV}
    work.mkdir(parents=True, exist_ok=True)
    for f in work.glob("*"):
        if f.is_file():
            f.unlink()
    cmd = blender_cmd() + ["--spec", str(spec_path), "--texdir", str(texdir), "--out", str(work),
                           "--preview-size", str(preview_size)]
    if script:
        cmd += ["--script", str(script)]
    cmd += extra or []
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "Blender-Timeout (>600 s): Skript zu aufwendig, vereinfachen."}
    res = read_json(work / "result.json")
    if res is None:
        tail = (proc.stderr or proc.stdout)[-1500:]
        return {"ok": False, "infra": True, "error": f"Blender lieferte kein Ergebnis (Exit {proc.returncode}):\n{tail}"}
    if not res.get("ok"):
        res["error"] = f"{res.get('error')}\n{res.get('trace', '')}".strip()
    return res


def make_images(spec: dict, conf: dict, outdir: Path, texdir: Path) -> dict:
    """Konzeptbild + Texturen. Alles optional: ohne Bild-API entstehen Modelle mit Flaechenfarben."""
    info = {"concept": False, "textures": [], "image_model": None}
    texdir.mkdir(parents=True, exist_ok=True)
    concept = generate_image(f"{spec['image_prompt']}, single object, three-quarter view, centered, entire object visible, "
                             f"isolated on a plain pure white background, soft even lighting, no shadow, no text, "
                             f"3D game asset concept art, {spec['style']}", 768)
    if concept:
        concept.save(outdir / "concept.webp", quality=82)
        info["concept"] = True
    size = conf["build"]["texture_size"]
    for m in spec["materials"]:
        if not m.get("texture_prompt"):
            continue
        tex = generate_image(f"{m['texture_prompt']}, seamless tileable texture, flat lighting, no perspective, "
                             f"{spec['style']}", size)
        if tex:
            tex.save(texdir / f"tex_{m['name']}.png")
            info["textures"].append(m["name"])
    ims = working_image_models()
    info["image_model"] = ims[0] if (concept or info["textures"]) and ims else None
    return info


def spec_for_prompt(spec: dict) -> str:
    keep = copy.deepcopy({k: spec[k] for k in ("name", "category", "style", "description", "poly_budget", "size_m", "materials", "build_notes")})
    for m in keep["materials"]:
        m.pop("texture_prompt", None)
    return json.dumps(keep, ensure_ascii=False, indent=2)


def png_to_webp(src: Path, dst: Path):
    Image.open(src).convert("RGBA").save(dst, quality=85, method=6)


def fill(template: str, **kw) -> str:
    for k, v in kw.items():
        template = template.replace("{" + k + "}", str(v))
    return template


def prompt_file(name: str) -> str:
    return (PIPELINE / "prompts" / name).read_text(encoding="utf-8")


@dataclass
class Cand:
    """Ein gebauter Kandidat (eine Version des Assets)."""
    method: str                    # "trellis" | "script"
    build: Path                    # Ordner mit model.glb, preview.png ...
    res: dict
    spec: dict                     # Spec-Stand (Materialien koennen durch Korrekturen geaendert sein)
    code: str | None = None
    prompt: str | None = None      # TRELLIS-Prompt
    mesh_model: str | None = None
    rv: dict | None = None


class Ctx:
    """Gemeinsamer Zustand eines Asset-Laufs."""
    def __init__(self, conf, spec, work, outdir, images):
        self.conf, self.spec, self.work, self.outdir, self.images = conf, spec, work, outdir, images
        self.texdir = work / "tex"
        self.concept_img = None     # PIL-Konzeptbild (oder None)
        self.concept_desc = ""      # Text-Analyse des Konzeptbilds durch die Vision-KI
        self.counter = 0

    def next_dir(self, prefix: str) -> Path:
        self.counter += 1
        return self.work / f"{prefix}_{self.counter}"


# --------------------------------------------------------------------- Bauen --

def script_build(cx: Ctx, spec: dict, request: list[dict] | None = None, code: str | None = None) -> tuple[Cand | None, str]:
    """Blender-Skript-Weg. `request` = Nachricht(en) an die Modellier-KI (erste Antwort liefert den Code),
    oder `code` = vorhandenes Skript (nur neu bauen, z. B. nach Textur-/Farbkorrektur)."""
    conf = cx.conf
    spec_path = cx.work / f"spec_{cx.counter + 1}.json"
    write_json(spec_path, spec)
    last_error, mesh_model = "", None
    for attempt in range(1, conf["build"]["mesh_attempts"] + 1):
        if attempt == 1 and code is not None:
            pass
        elif attempt == 1:
            code = extract_code(chat(request, task="mesh"))
        else:
            fix = fill(prompt_file("fix.md"), NAME=spec["name"], ERROR=last_error[-2500:], CODE=code,
                       BUDGET=spec["poly_budget"], SIZE=spec["size_m"])
            code = extract_code(chat([{"role": "user", "content": fix}], task="mesh"))
        mesh_model = nvidia_client.LAST_MODEL or mesh_model
        problems = check_script(code)
        if problems:
            last_error = "Statische Pruefung: " + "; ".join(problems)
            print(f"[{spec['id']}] Skript-Versuch {attempt}: {last_error}", flush=True)
            continue
        script = cx.work / "script.py"
        script.write_text(code, encoding="utf-8")
        build = cx.next_dir("build")
        res = run_blender(script, spec_path, cx.texdir, build, conf["build"]["preview_size"])
        if not res.get("ok"):
            if res.get("infra"):
                raise RuntimeError(res["error"])
            last_error = res["error"]
            print(f"[{spec['id']}] Skript-Versuch {attempt}: Blender-Fehler: {last_error[:300]}", flush=True)
            continue
        png_to_webp(build / "preview.png", build / "preview.webp")
        problems = check_outputs(build, spec, res, conf)
        if problems:
            last_error = "Qualitaetspruefung: " + "; ".join(problems)
            print(f"[{spec['id']}] Skript-Versuch {attempt}: {last_error}", flush=True)
            continue
        return Cand("script", build, res, spec, code=code, mesh_model=mesh_model), ""
    return None, last_error[-800:]


def trellis_build(cx: Ctx, spec: dict, prompt: str) -> tuple[Cand | None, str]:
    """Text-zu-3D mit TRELLIS, danach Import/Decimate/Normalisieren in Blender."""
    t = cx.conf["trellis"]
    glb = generate_trellis(prompt[:77])
    if not glb:
        return None, "TRELLIS lieferte kein Modell"
    raw = cx.work / f"trellis_raw_{cx.counter + 1}.glb"
    raw.write_bytes(glb)
    spec_path = cx.work / f"spec_{cx.counter + 1}.json"
    write_json(spec_path, spec)
    build = cx.next_dir("build")
    res = run_blender(None, spec_path, cx.texdir, build, cx.conf["build"]["preview_size"],
                      ["--import-glb", str(raw), "--target-tris", str(t["target_tris"]), "--texture-max", str(t["texture_max"])])
    if not res.get("ok"):
        return None, f"TRELLIS-Import: {res.get('error', '')[:300]}"
    png_to_webp(build / "preview.png", build / "preview.webp")
    problems = check_outputs(build, {**spec, "poly_budget": t["target_tris"]}, res, cx.conf)
    if problems:
        return None, "Qualitaetspruefung: " + "; ".join(problems)
    return Cand("trellis", build, res, spec, prompt=prompt), ""


# ------------------------------------------------------------------ Korrigieren --

def apply_texture_and_color_fixes(cx: Ctx, spec: dict, rv: dict) -> dict:
    """Textur-Korrekturen gehen an die Bild-KI, Farb-Korrekturen werden direkt in die Spec uebernommen."""
    spec = copy.deepcopy(spec)
    size = cx.conf["build"]["texture_size"]
    for fx in rv["texture_fixes"]:
        m = next((m for m in spec["materials"] if m["name"] == fx["material"]), None)
        if not m:
            continue
        print(f"[{spec['id']}] Bild-KI: neue Textur fuer {m['name']}: {fx['better_prompt'][:80]}", flush=True)
        tex = generate_image(f"{fx['better_prompt']}, seamless tileable texture, flat lighting, no perspective, {spec['style']}", size)
        if tex:
            tex.save(cx.texdir / f"tex_{m['name']}.png")
            m["texture_prompt"] = fx["better_prompt"]
    for fx in rv["color_fixes"]:
        m = next((m for m in spec["materials"] if m["name"] == fx["material"]), None)
        if m:
            m["color"] = fx["color"]
    return spec


def correct(cx: Ctx, cand: Cand, rv: dict) -> tuple[Cand | None, str]:
    """Schickt die Korrekturen der Pruefer-KI an die jeweils zustaendige KI und baut neu."""
    spec = cand.spec
    if cand.method == "trellis":
        # TRELLIS-Prompt neu schreiben lassen (Textmodell), dann neu generieren
        msg = fill(prompt_file("correct_trellis.md"), NAME=spec["name"], STYLE=spec["style"], PROMPT=cand.prompt,
                   LOOKS_LIKE=rv["looks_like"], FEEDBACK=feedback_text(rv))
        try:
            new_prompt = str(extract_json(chat([{"role": "user", "content": msg}], task="ideas"))["trellis_prompt"]).strip()[:77]
        except (ValueError, KeyError, TypeError) as e:
            return None, f"Prompt-Korrektur fehlgeschlagen: {e}"
        print(f"[{spec['id']}] Korrektur an TRELLIS-Prompt-KI: '{cand.prompt}' -> '{new_prompt}'", flush=True)
        return trellis_build(cx, spec, new_prompt)

    # Skript-Weg: Texturen/Farben an die Bild-KI bzw. Spec, Geometrie an die Modellier-KI
    new_spec = apply_texture_and_color_fixes(cx, spec, rv) if (rv["texture_fixes"] or rv["color_fixes"]) else spec
    if rv["geometry_problems"]:
        msg = fill(prompt_file("correct_mesh.md"), NAME=spec["name"], SCORE=rv["score"], LOOKS_LIKE=rv["looks_like"],
                   FEEDBACK=feedback_text(rv), SPEC=spec_for_prompt(new_spec), CODE=cand.code,
                   CONCEPT=cx.concept_desc or "(kein Referenzbild verfuegbar)",
                   BUDGET=spec["poly_budget"], SIZE=spec["size_m"])
        print(f"[{spec['id']}] Korrektur an Modellier-KI: {len(rv['geometry_problems'])} Punkte", flush=True)
        return script_build(cx, new_spec, request=[{"role": "user", "content": msg}])
    if new_spec is spec:
        return None, "keine umsetzbaren Korrekturen"
    return script_build(cx, new_spec, code=cand.code)   # nur Texturen/Farben geaendert: Skript bleibt


def run_method(cx: Ctx, method: str) -> tuple[Cand | None, list[dict], str]:
    """Baut mit einer Methode und fuehrt die Pruefdurchlaeufe aus. Gibt (bestes Ergebnis, Verlauf, Fehler) zurueck."""
    conf, spec = cx.conf, cx.spec
    if method == "trellis":
        if not conf["trellis"]["enabled"]:
            return None, [], "TRELLIS deaktiviert"
        cand, err = trellis_build(cx, spec, (spec.get("trellis_prompt") or f"{spec['style']} {spec['name']}")[:77])
    else:
        req = [{"role": "user", "content": fill(prompt_file("meshscript.md"), SPEC=spec_for_prompt(spec),
                                                 CONCEPT=cx.concept_desc or "(kein Referenzbild verfuegbar, folge den Bau-Hinweisen)")}]
        cand, err = script_build(cx, spec, request=req)
    if not cand:
        return None, [], err

    rcfg = conf["review"]
    history, cands = [], []
    passes = rcfg["passes"] if rcfg["enabled"] else 0
    for p in range(1, passes + 1):
        rv = review_asset(cand.build, cand.spec, cx.concept_img, cx.concept_desc)
        if rv is None:                      # Pruefer nicht erreichbar: Kandidat ohne Bewertung uebernehmen
            cands.append(cand)
            break
        cand.rv = rv
        cands.append(cand)
        history.append({"pass": p, "method": method, "score": rv["score"], "looks_like": rv["looks_like"],
                        "geometry_problems": rv["geometry_problems"], "texture_fixes": len(rv["texture_fixes"]),
                        "color_fixes": len(rv["color_fixes"]), "criteria": rv.get("criteria")})
        print(f"[{spec['id']}] Pruefdurchlauf {p}/{passes} ({method}): Score {rv['score']}/10 - {rv['looks_like']}", flush=True)
        clean = not (rv["geometry_problems"] or rv["texture_fixes"] or rv["color_fixes"])
        if (rv["score"] >= rcfg["skip_above"] and clean) or p == passes:
            break
        nxt, err = correct(cx, cand, rv)
        if not nxt:
            print(f"[{spec['id']}] Korrektur nicht moeglich ({err}), behalte bisher bestes Ergebnis", flush=True)
            break
        cand = nxt
    best = max(enumerate(cands), key=lambda ic: ((ic[1].rv or {"score": 5})["score"], ic[0]))[1]   # bester Score, bei Gleichstand der spaetere
    need = conf["trellis"]["min_score"] if method == "trellis" else rcfg["accept_score"]
    if best.rv and best.rv["score"] < need:
        return None, history, f"Review-Score {best.rv['score']}/10 unter Mindestwert {need} ({method})"
    return best, history, ""


def finalize(cx: Ctx, best: Cand, history: list[dict]) -> None:
    out, spec = cx.outdir, best.spec
    for name in ("model.glb", "model.fbx", "preview.webp"):
        if (best.build / name).exists():
            shutil.copy(best.build / name, out / name)
    if best.code:
        (out / "script.py").write_text(best.code, encoding="utf-8")
    chosen = next((i for i, c in enumerate(history) if best.rv and c["score"] == best.rv["score"]), None)
    meta = {
        **{k: spec[k] for k in ("id", "name", "category", "style", "description", "tags", "size_m", "materials")},
        "created": now_iso(),
        "method": best.method,
        "tris": best.res["tris"], "verts": best.res["verts"], "dims": best.res["dims"],
        "poly_budget": spec["poly_budget"],
        "models": {"llm": best.mesh_model, "image": cx.images["image_model"],
                   "text_to_3d": "microsoft/trellis" if best.method == "trellis" else None,
                   "reviewer": cx.conf["nvidia"]["models"]["review"][0]},
        "review": ({"score": best.rv["score"], "looks_like": best.rv["looks_like"], "passes": len(history),
                    "chosen_pass": (chosen + 1) if chosen is not None else None,
                    "scores": [h["score"] for h in history], "criteria": best.rv.get("criteria") or None,
                    "draft": best.rv["score"] < cx.conf["review"].get("draft_below", 0)} if best.rv else None),
        "review_history": history,
        "files": {
            "glb": "model.glb", "preview": "preview.webp",
            **({"script": "script.py"} if best.code else {}),
            **({"fbx": "model.fbx"} if (out / "model.fbx").exists() else {}),
            **({"concept": "concept.webp"} if cx.images["concept"] else {}),
        },
        "bytes": {n: (out / n).stat().st_size for n in ("model.glb", "model.fbx") if (out / n).exists()},
    }
    write_json(out / "meta.json", meta)


def process(spec_id: str, out_root: Path) -> dict:
    conf = cfg()
    spec = read_json(QUEUE_PENDING / f"{spec_id}.json")
    if not spec:
        return {"ok": False, "id": spec_id, "error": "Spec nicht gefunden"}
    outdir = out_root / spec_id
    shutil.rmtree(outdir, ignore_errors=True)
    outdir.mkdir(parents=True)
    work = Path(tempfile.mkdtemp(prefix="blend_"))

    status = {"ok": False, "id": spec_id}
    try:
        cx = Ctx(conf, spec, work, outdir, None)
        cx.images = make_images(spec, conf, outdir, cx.texdir)
        print(f"[{spec_id}] Bilder: {cx.images}", flush=True)
        if cx.images["concept"]:
            cx.concept_img = Image.open(outdir / "concept.webp").convert("RGB")
            if conf["review"].get("describe_concept", True):
                cx.concept_desc = describe_concept(cx.concept_img, spec)
                print(f"[{spec_id}] Referenzanalyse: {cx.concept_desc[:160].replace(chr(10), ' ')}...", flush=True)

        errors, all_history = [], []
        for method in ("trellis", "script"):
            best, history, err = run_method(cx, method)
            all_history += history
            if best:
                finalize(cx, best, all_history)
                status = {"ok": True, "id": spec_id, "method": best.method,
                          "score": best.rv["score"] if best.rv else None, "passes": len(history)}
                break
            errors.append(f"{method}: {err}")
            print(f"[{spec_id}] Weg '{method}' nicht erfolgreich ({err})", flush=True)
        else:
            status = {"ok": False, "id": spec_id, "error": " | ".join(errors)[-800:]}
    except BudgetExceeded as e:
        status = {"ok": False, "id": spec_id, "error": str(e), "retry_later": True}
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        status = {"ok": False, "id": spec_id, "error": f"{type(e).__name__}: {e}"[-800:]}
    finally:
        shutil.rmtree(work, ignore_errors=True)

    write_json(outdir / "status.json", status)
    print(f"[{spec_id}] Ergebnis: {status}", flush=True)
    return status


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--out", default="out")
    args = ap.parse_args()
    process(args.id, Path(args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
