"""Stufe 2-5 fuer EIN Asset: Bilder -> Blender-Skript (Nemotron) -> Build -> QA.

Ergebnis in out/<id>/ :  model.glb, model.fbx, preview.webp, concept.webp?, script.py, meta.json, status.json
Der Prozess endet immer mit Exit-Code 0; Erfolg/Misserfolg steht in status.json.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

from PIL import Image

from common import PIPELINE, QUEUE_PENDING, cfg, now_iso, read_json, write_json
import nvidia_client
from nvidia_client import BudgetExceeded, chat, extract_code, generate_image, generate_trellis, working_image_models
from review import review_preview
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
    keep = {k: spec[k] for k in ("name", "category", "style", "description", "poly_budget", "size_m", "materials", "build_notes")}
    for m in keep["materials"]:
        m.pop("texture_prompt", None)
    return json.dumps(keep, ensure_ascii=False, indent=2)


def png_to_webp(src: Path, dst: Path):
    Image.open(src).convert("RGBA").save(dst, quality=85, method=6)


def accept(build: Path, res: dict, spec: dict, conf: dict, outdir: Path, images: dict, method: str,
           attempt: int, mesh_model: str | None, code: str | None, qa_spec: dict | None = None) -> tuple[bool, str]:
    """QA + visuelle Pruefung + Ablegen der Dateien. Gibt (ok, Fehlertext) zurueck."""
    png_to_webp(build / "preview.png", build / "preview.webp")
    problems = check_outputs(build, qa_spec or spec, res, conf)
    if problems:
        return False, "Qualitaetspruefung: " + "; ".join(problems)

    rv = None
    if conf["review"]["enabled"]:
        rv = review_preview(build / "preview.png", spec)
        if rv:
            print(f"[{spec['id']}] Review: {rv}", flush=True)
            need = (conf["review"]["min_score"] if attempt < conf["build"]["mesh_attempts"]
                    else conf["review"]["last_attempt_min_score"])
            if method == "trellis":
                need = conf["review"]["last_attempt_min_score"]
            if rv["score"] < need:
                return False, (f"Visuelle Pruefung (Score {rv['score']}/10, du siehst aus wie: {rv['looks_like']}). "
                               "Probleme: " + "; ".join(rv["problems"] or ["Objekt nicht erkennbar"]))

    for name in ("model.glb", "model.fbx", "preview.webp"):
        if (build / name).exists():
            shutil.copy(build / name, outdir / name)
    if code:
        (outdir / "script.py").write_text(code, encoding="utf-8")
    meta = {
        **{k: spec[k] for k in ("id", "name", "category", "style", "description", "tags", "size_m", "materials")},
        "created": now_iso(),
        "method": method,
        "tris": res["tris"], "verts": res["verts"], "dims": res["dims"],
        "poly_budget": spec["poly_budget"],
        "attempts": attempt,
        "models": {"llm": mesh_model, "image": images["image_model"],
                   "image_to_3d": "microsoft/trellis" if method == "trellis" else None},
        "review": rv,
        "files": {
            "glb": "model.glb", "preview": "preview.webp",
            **({"script": "script.py"} if code else {}),
            **({"fbx": "model.fbx"} if (outdir / "model.fbx").exists() else {}),
            **({"concept": "concept.webp"} if images["concept"] else {}),
        },
        "bytes": {n: (outdir / n).stat().st_size for n in ("model.glb", "model.fbx") if (outdir / n).exists()},
    }
    write_json(outdir / "meta.json", meta)
    return True, ""


def try_trellis(spec: dict, conf: dict, outdir: Path, work: Path, spec_path: Path, texdir: Path, images: dict) -> tuple[bool, str]:
    """Weg A: Referenzbild -> TRELLIS -> Blender (Import, Decimate, Normalisieren, Export)."""
    t = conf["trellis"]
    if not t["enabled"] or not images["concept"]:
        return False, "TRELLIS nicht aktiv oder kein Referenzbild"
    img = Image.open(outdir / "concept.webp").convert("RGB")
    glb = generate_trellis(img)
    if not glb:
        return False, "TRELLIS lieferte kein Modell"
    raw = work / "trellis_raw.glb"
    raw.write_bytes(glb)
    res = run_blender(None, spec_path, texdir, work / "build_t", conf["build"]["preview_size"],
                      ["--import-glb", str(raw), "--target-tris", str(t["target_tris"]), "--texture-max", str(t["texture_max"])])
    if not res.get("ok"):
        return False, f"TRELLIS-Import: {res.get('error', '')[:300]}"
    qa_spec = {**spec, "poly_budget": t["target_tris"]}
    ok, err = accept(work / "build_t", res, spec, conf, outdir, images, "trellis", 1, None, None, qa_spec)
    return ok, err


def process(spec_id: str, out_root: Path) -> dict:
    conf = cfg()
    spec = read_json(QUEUE_PENDING / f"{spec_id}.json")
    if not spec:
        return {"ok": False, "id": spec_id, "error": "Spec nicht gefunden"}
    outdir = out_root / spec_id
    shutil.rmtree(outdir, ignore_errors=True)
    outdir.mkdir(parents=True)
    work = Path(tempfile.mkdtemp(prefix="blend_"))
    texdir = work / "tex"
    spec_path = work / "spec.json"
    write_json(spec_path, spec)

    status = {"ok": False, "id": spec_id}
    try:
        images = make_images(spec, conf, outdir, texdir)
        print(f"[{spec_id}] Bilder: {images}", flush=True)

        # ---- Weg A: Image-to-3D mit TRELLIS (nutzt das Referenzbild wirklich)
        ok, err = try_trellis(spec, conf, outdir, work, spec_path, texdir, images)
        if ok:
            status = {"ok": True, "id": spec_id, "method": "trellis"}
            write_json(outdir / "status.json", status)
            print(f"[{spec_id}] Ergebnis: {status}", flush=True)
            shutil.rmtree(work, ignore_errors=True)
            return status
        print(f"[{spec_id}] TRELLIS-Weg nicht erfolgreich ({err}) -> Blender-Skript-Weg", flush=True)
        for n in ("model.glb", "model.fbx", "preview.webp"):
            (outdir / n).unlink(missing_ok=True)

        # ---- Weg B: Blender-Skript vom Sprachmodell
        prompt = (PIPELINE / "prompts" / "meshscript.md").read_text(encoding="utf-8").replace("{SPEC}", spec_for_prompt(spec))
        messages = [{"role": "user", "content": prompt}]
        code, last_error, mesh_model = "", "", None
        for attempt in range(1, conf["build"]["mesh_attempts"] + 1):
            if attempt == 1:
                code = extract_code(chat(messages, task="mesh"))
            else:
                fix = (PIPELINE / "prompts" / "fix.md").read_text(encoding="utf-8")
                fix = (fix.replace("{NAME}", spec["name"]).replace("{ERROR}", last_error[-2500:]).replace("{CODE}", code)
                       .replace("{BUDGET}", str(spec["poly_budget"])).replace("{SIZE}", str(spec["size_m"])))
                code = extract_code(chat([{"role": "user", "content": fix}], task="mesh"))
            mesh_model = nvidia_client.LAST_MODEL

            problems = check_script(code)
            if problems:
                last_error = "Statische Pruefung: " + "; ".join(problems)
                print(f"[{spec_id}] Versuch {attempt}: {last_error}", flush=True)
                continue
            script = work / "script.py"
            script.write_text(code, encoding="utf-8")

            res = run_blender(script, spec_path, texdir, work / "build", conf["build"]["preview_size"])
            if not res.get("ok"):
                if res.get("infra"):  # Blender selbst kaputt: Modell kann nichts reparieren
                    raise RuntimeError(res["error"])
                last_error = res["error"]
                print(f"[{spec_id}] Versuch {attempt}: Blender-Fehler: {last_error[:300]}", flush=True)
                continue

            ok, err = accept(work / "build", res, spec, conf, outdir, images, "script", attempt, mesh_model, code)
            if ok:
                status = {"ok": True, "id": spec_id, "method": "script", "attempts": attempt}
                break
            last_error = err
            print(f"[{spec_id}] Versuch {attempt}: {last_error}", flush=True)
        else:
            status = {"ok": False, "id": spec_id, "error": last_error[-800:]}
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
