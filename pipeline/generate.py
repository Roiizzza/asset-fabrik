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
import time

import live
import traceback
from pathlib import Path

from dataclasses import dataclass, field

from PIL import Image, ImageStat

from common import ASSETS, DOCS, HEX_RE, PIPELINE, QUEUE_PENDING, cfg, inbox_glbs, load_catalog, now_iso, read_json, write_json
import nvidia_client
from nvidia_client import ApiError, BudgetExceeded, chat, extract_code, extract_json, generate_image, generate_trellis, soften_prompt, working_image_models
from review import build_sheet, describe_concept, feedback_text, review_asset, _data_url
from qa import check_outputs, check_script

SECRET_ENV = ("NVIDIA_API_KEY", "OPENROUTER_API_KEY", "GITHUB_TOKEN", "GH_TOKEN", "LIVE_TOKEN")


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


def make_images(spec: dict, conf: dict, outdir: Path, texdir: Path, textures: bool = True) -> dict:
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
    for m in (spec["materials"] if textures else []):
        if not m.get("texture_prompt"):
            continue
        tex = generate_image(f"{m['texture_prompt']}, seamless tileable texture, flat lighting, no perspective, "
                             f"{spec['style']}", size)
        if tex:
            tex.save(texdir / f"raw_{m['name']}.png")
            tint_texture(texdir / f"raw_{m['name']}.png", texdir / f"tex_{m['name']}.png", m["color"])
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


DOCS_CURATED = DOCS / "curated.json"
_T0 = time.monotonic()


def elapsed_frac(conf: dict) -> float:
    """Anteil des Zeitbudgets pro Asset, der schon verbraucht ist."""
    return (time.monotonic() - _T0) / 60 / max(conf["build"].get("asset_budget_min", 45), 1)


def tint_texture(raw: Path, out: Path, color: str) -> None:
    """Faerbt eine Textur auf die Materialfarbe um, behaelt aber ihre Helligkeitsstruktur (Maserung, Fugen ...).
    Ohne das waere Holz blass und Metall bunt, weil die Bild-KI die Farben frei erfindet."""
    im = Image.open(raw).convert("RGB")
    gray = im.convert("L")
    mean = max(ImageStat.Stat(gray).mean[0], 1.0)
    rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    chans = []
    for c in rgb:
        lut = [max(0, min(255, int(c * (1 + 0.85 * (l / mean - 1))))) for l in range(256)]
        chans.append(gray.point(lut))
    Image.merge("RGB", chans).save(out)


def retint_all(cx, spec: dict) -> None:
    for m in spec["materials"]:
        raw = cx.texdir / f"raw_{m['name']}.png"
        if raw.exists() and HEX_RE.match(str(m.get("color", ""))):
            tint_texture(raw, cx.texdir / f"tex_{m['name']}.png", m["color"])


def exemplar_block(spec: dict, n: int) -> str:
    """Skripte der bestbewerteten bestehenden Assets (gleiche Kategorie zuerst) als Vorbild fuer die Modellier-KI."""
    if n <= 0:
        return ""
    cands = []
    ok = (read_json(DOCS_CURATED, {}) or {}).get("items", {})   # vom Nutzer als brauchbar markierte Assets zuerst
    for a in load_catalog().get("assets", []):
        rv = a.get("review") or {}
        f = ASSETS / a["id"] / "script.py"
        if a.get("method") == "script" and f.exists() and a["id"] != spec.get("id") and (rv.get("score", 0) >= 6 or a["id"] in ok):
            cands.append((a["id"] in ok, a["category"] == spec["category"], rv.get("score", 0), a["created"], a, f))
    cands.sort(key=lambda c: c[:4], reverse=True)
    out = []
    for *_, a, f in cands[:n]:
        score = (a.get("review") or {}).get("score", "?")
        code = f.read_text(encoding="utf-8")[:5000]
        out.append(f"## {a['name']} ({'vom Nutzer als brauchbar markiert' if a['id'] in ok else f'Pruefer-Score {score}/10'}, gut gelungen)\n```python\n{code}\n```")
    if not out:
        return ""
    return ("# Erprobte Beispiele aus dieser Fabrik (so detailliert und strukturiert soll dein Skript etwa sein; "
            "kopiere sie nicht, baue dein Objekt)\n" + "\n\n".join(out) + "\n")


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
    source: str = "text"          # "text" (Text-Modellierer), "vision" (Modellierer mit Bildsicht), "trellis"
    pass_no: int = 0


class Ctx:
    """Gemeinsamer Zustand eines Asset-Laufs."""
    def __init__(self, conf, spec, work, outdir, images):
        self.conf, self.spec, self.work, self.outdir, self.images = conf, spec, work, outdir, images
        self.texdir = work / "tex"
        self.concept_img = None     # PIL-Konzeptbild (oder None)
        self.concept_desc = ""      # Text-Analyse des Konzeptbilds durch die Vision-KI
        self.trellis_prompts: list[str] = []   # Prompt-Varianten (max. 77 Zeichen) aus dem Konzeptbild
        self.trellis_deadline = 0.0
        self.counter = 0

    def next_dir(self, prefix: str) -> Path:
        self.counter += 1
        return self.work / f"{prefix}_{self.counter}"


# --------------------------------------------------------------------- Bauen --

def script_build(cx: Ctx, spec: dict, request: list[dict] | None = None, code: str | None = None,
                 task: str = "mesh") -> tuple[Cand | None, str]:
    """Blender-Skript-Weg. `request` = Nachricht(en) an die Modellier-KI (erste Antwort liefert den Code),
    oder `code` = vorhandenes Skript (nur neu bauen, z. B. nach Textur-/Farbkorrektur)."""
    live.event("kimi", "schreibt ein Blender-Skript (Reserve)")
    conf = cx.conf
    spec_path = cx.work / f"spec_{cx.counter + 1}.json"
    write_json(spec_path, spec)
    last_error, mesh_model = "", None
    for attempt in range(1, conf["build"]["mesh_attempts"] + 1):
        if attempt == 1 and code is not None:
            pass
        elif attempt == 1:
            code = extract_code(chat(request, task=task))
        else:
            fix = fill(prompt_file("fix.md"), NAME=spec["name"], ERROR=last_error[-2500:], CODE=code,
                       BUDGET=spec["poly_budget"], SIZE=spec["size_m"])
            code = extract_code(chat([{"role": "user", "content": fix}], task=task))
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


def make_trellis_prompts(cx: Ctx) -> list[str]:
    """Drei TRELLIS-Prompt-Varianten (<= 77 Zeichen) aus Idee und Referenzbild-Analyse (Form / Material+Farbe / Details)."""
    spec = cx.spec
    base = (spec.get("trellis_prompt") or f"{spec['style']} {spec['name']}")[:77]
    if not cx.concept_desc:
        return [base]
    msg = fill(prompt_file("trellis_prompts.md"), NAME=spec["name"], STYLE=spec["style"], DESCRIPTION=spec["description"],
               PROMPT=base, CONCEPT=cx.concept_desc)
    try:
        items = extract_json(chat([{"role": "user", "content": msg}], task="ideas"))["prompts"]
        out = [str(s).strip()[:77] for s in items if str(s).strip()]
    except (ApiError, ValueError, KeyError, TypeError) as e:
        print(f"[{spec['id']}] Prompt-Varianten nicht moeglich ({e}), nutze Standard-Prompt", flush=True)
        out = []
    return (out[:3] or []) + [base]


def trellis_build(cx: Ctx, spec: dict, prompt: str, extra: dict | None = None,
                  max_tries: int | None = None) -> tuple[Cand | None, str]:
    """Text-zu-3D mit TRELLIS (bei Serverfehlern wiederholt), danach Import/Decimate/Normalisieren in Blender.
    Fehlertexte mit Praefix "INFRA" bedeuten: TRELLIS hat gar kein Modell geliefert (Dienst gestoert)."""
    t = cx.conf["trellis"]
    live.event("trixie", "erzeugt das 3D-Modell")
    pre = inbox_glbs(spec["id"])
    glb = None
    if pre:                      # Colab-Ersatzweg: fertiges TRELLIS-Rohmodell aus inbox/ verwenden
        k = cx.counter
        if k >= len(pre):
            return None, "inbox-Rohmodelle verbraucht"
        glb, note = pre[k].read_bytes(), f"inbox: {pre[k].name}"
        print(f"[{spec['id']}] TRELLIS-Rohmodell aus inbox/: {pre[k].name}", flush=True)
        if glb[:4] != b"glTF":
            glb, note = None, "FATAL: inbox-Datei ist keine GLB"
    else:
        glb, note = generate_trellis(prompt[:77], extra=extra, deadline=cx.trellis_deadline, max_tries=max_tries)
    for lvl in (1, 2):          # Inhaltsfilter: Prompt entschaerfen, dann auf das Grundobjekt kuerzen
        if glb or not note.startswith("FILTER"):
            break
        soft = soften_prompt(prompt, lvl)
        print(f"[{spec.get('id')}] Inhaltsfilter: neuer Prompt (Stufe {lvl}): {soft}", flush=True)
        glb, note = generate_trellis(soft, extra=extra, deadline=cx.trellis_deadline, max_tries=max_tries)
    if not glb:
        if note.startswith("FILTER"):
            return None, "TRELLIS fehlerhaft: Inhaltsfilter blockiert den Prompt: " + note[:150]
        return None, ("TRELLIS fehlerhaft: " if note.startswith("FATAL") else "INFRA: TRELLIS lieferte kein Modell: ") + note[:200]
    live.event("trixie", "importiert und vereinfacht das Modell")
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
            tex.save(cx.texdir / f"raw_{m['name']}.png")
            m["texture_prompt"] = fx["better_prompt"]
    for fx in rv["color_fixes"]:
        m = next((m for m in spec["materials"] if m["name"] == fx["material"]), None)
        if m:
            m["color"] = fx["color"]
    retint_all(cx, spec)
    return spec


def correct(cx: Ctx, cand: Cand, rv: dict) -> tuple[list[Cand], str]:
    """Schickt die Korrekturen der Pruefer-KI an die jeweils zustaendigen KIs und baut neu. Liefert 0 bis 2 neue Kandidaten."""
    spec = cand.spec
    if cand.method == "trellis":
        msg = fill(prompt_file("correct_trellis.md"), NAME=spec["name"], STYLE=spec["style"], PROMPT=cand.prompt,
                   LOOKS_LIKE=rv["looks_like"], FEEDBACK=feedback_text(rv))
        try:
            new_prompt = str(extract_json(chat([{"role": "user", "content": msg}], task="ideas"))["trellis_prompt"]).strip()[:77]
        except (ApiError, ValueError, KeyError, TypeError) as e:
            return [], f"Prompt-Korrektur fehlgeschlagen: {e}"
        live.event("ida", "verbessert den Prompt nach der Pruefung")
        print(f"[{spec['id']}] Korrektur an TRELLIS-Prompt-KI: '{cand.prompt}' -> '{new_prompt}'", flush=True)
        t = cx.conf["trellis"]
        sweep = t.get("sweep") or [{}]
        out, err = [], ""
        for i in range(int(t.get("correction_candidates", 1))):
            if i and elapsed_frac(cx.conf) > 0.75:
                break
            c, e = trellis_build(cx, spec, new_prompt, extra=sweep[i % len(sweep)], max_tries=None if i == 0 else 3)
            if c:
                c.source = "trellis"
                out.append(c)
            else:
                err = err or e
        return out, err

    # Skript-Weg: Texturen/Farben an die Bild-KI bzw. Spec, Geometrie an die Modellier-KIs
    new_spec = apply_texture_and_color_fixes(cx, spec, rv) if (rv["texture_fixes"] or rv["color_fixes"]) else spec
    if not rv["geometry_problems"]:
        if new_spec is spec:
            return [], "keine umsetzbaren Korrekturen"
        c, err = script_build(cx, new_spec, code=cand.code)   # nur Texturen/Farben geaendert: Skript bleibt
        if c:
            c.source = cand.source
        return ([c] if c else []), err
    msg = fill(prompt_file("correct_mesh.md"), NAME=spec["name"], SCORE=rv["score"], LOOKS_LIKE=rv["looks_like"],
               FEEDBACK=feedback_text(rv), SPEC=spec_for_prompt(new_spec), CODE=cand.code,
               CONCEPT=cx.concept_desc or "(kein Referenzbild verfuegbar)", BUDGET=spec["poly_budget"], SIZE=spec["size_m"])
    print(f"[{spec['id']}] Korrektur an Modellier-KI: {len(rv['geometry_problems'])} Punkte", flush=True)
    out, errs = [], []
    c, err = script_build(cx, new_spec, request=[{"role": "user", "content": msg}])
    if c:
        c.source = "text"
        out.append(c)
    else:
        errs.append(err)
    if cx.conf["review"].get("vision_candidates") and cx.concept_img is not None:
        # Modellier-KI mit Bildsicht: sieht Referenz UND das aktuelle Modell (4 Ansichten) nebeneinander
        vmsg = msg + ("\n\nDas Bild zeigt LINKS die Referenz (Ziel) und rechts dein aktuelles Modell in vier Ansichten. "
                      "Gleiche die Form direkt mit der Referenz ab.")
        vreq = [{"role": "user", "content": [{"type": "text", "text": vmsg},
                {"type": "image_url", "image_url": {"url": _data_url(build_sheet(cand.build, cx.concept_img))}}]}]
        try:
            vc, verr = script_build(cx, new_spec, request=vreq, task="vision_mesh")
        except (ApiError, ValueError) as e:
            vc, verr = None, f"Vision-Modellierer: {e}"
        if vc:
            vc.source = "vision"
            out.append(vc)
        else:
            print(f"[{spec['id']}] Vision-Korrektur nicht moeglich: {str(verr)[:200]}", flush=True)
    return out, "; ".join(errs)


def initial_script_cands(cx: Ctx) -> tuple[list[Cand], str]:
    """Erster Bau: Text-Modellierer (mit Referenz-Analyse und Beispielen) und Modellierer mit Bildsicht (sieht das Konzeptbild)."""
    spec, rcfg = cx.spec, cx.conf["review"]
    base = fill(prompt_file("meshscript.md"), SPEC=spec_for_prompt(spec),
                CONCEPT=cx.concept_desc or "(kein Referenzbild verfuegbar, folge den Bau-Hinweisen)",
                EXAMPLES=exemplar_block(spec, rcfg.get("examples", 0)))
    out, err = [], ""
    c, err = script_build(cx, spec, request=[{"role": "user", "content": base}])
    if c:
        c.source = "text"
        out.append(c)
    if rcfg.get("vision_candidates") and cx.concept_img is not None and elapsed_frac(cx.conf) < 0.5:
        vtxt = base + "\n\nAnbei das Referenzbild des Objekts. Baue es so genau wie moeglich nach (Teile, Proportionen, Details)."
        concept = cx.concept_img.copy()
        concept.thumbnail((768, 768))
        vreq = [{"role": "user", "content": [{"type": "text", "text": vtxt},
                {"type": "image_url", "image_url": {"url": _data_url(concept)}}]}]
        try:
            vc, verr = script_build(cx, spec, request=vreq, task="vision_mesh")
        except (ApiError, ValueError) as e:
            vc, verr = None, f"Vision-Modellierer: {e}"
        if vc:
            vc.source = "vision"
            out.append(vc)
        else:
            print(f"[{spec['id']}] Vision-Modellierer lieferte nichts: {str(verr)[:200]}", flush=True)
            err = err or verr
    return out, err


def run_method(cx: Ctx, method: str) -> tuple[Cand | None, list[dict], str]:
    """Baut mit einer Methode (ggf. mehrere Kandidaten) und fuehrt die Pruefdurchlaeufe aus.
    Gibt (bestes Ergebnis, Verlauf, Fehler) zurueck."""
    conf, spec = cx.conf, cx.spec
    if method == "trellis":
        tc = conf["trellis"]
        if not tc["enabled"]:
            return None, [], "TRELLIS deaktiviert"
        cx.trellis_deadline = time.monotonic() + tc.get("retry_window_min", 25) * 60
        prompts = cx.trellis_prompts or [(spec.get("trellis_prompt") or f"{spec['style']} {spec['name']}")[:77]]
        sweep = tc.get("sweep") or [{}]
        first, err = [], ""
        for i in range(int(tc.get("candidates", 1))):
            if i and elapsed_frac(conf) > 0.5:
                break
            # erster Kandidat wird bis zum Ende des Retry-Fensters wiederholt, weitere nur kurz (Bonus)
            c, e = trellis_build(cx, spec, prompts[i % len(prompts)], extra=sweep[i % len(sweep)], max_tries=None if i == 0 else 3)
            if c:
                c.source = "trellis"
                first.append(c)
                print(f"[{spec['id']}] TRELLIS-Kandidat {i + 1}: '{c.prompt}'", flush=True)
            else:
                err = err or e
                if i == 0 and e.startswith("INFRA"):
                    break       # Dienst gestoert: nicht noch mehr Zeit verbrennen
    else:
        first, err = initial_script_cands(cx)
    if not first:
        return None, [], err

    rcfg = conf["review"]
    history: list[dict] = []
    scored: list[Cand] = []
    passes = rcfg["passes"] if rcfg["enabled"] else 0

    def review_all(cands: list[Cand], p: int) -> bool:
        ok = False
        for c in cands:
            c.pass_no = p
            live.event("vera", f"prueft das Modell (Durchlauf {p}/{passes})")
            rv = review_asset(c.build, c.spec, cx.concept_img, cx.concept_desc)
            scored.append(c)
            if rv is None:              # Pruefer nicht erreichbar: Kandidat ohne Bewertung uebernehmen
                continue
            ok = True
            c.rv = rv
            history.append({"pass": p, "method": method, "source": c.source, "score": rv["score"],
                            "looks_like": rv["looks_like"], "geometry_problems": rv["geometry_problems"],
                            "texture_fixes": len(rv["texture_fixes"]), "color_fixes": len(rv["color_fixes"]),
                            "criteria": rv.get("criteria")})
            print(f"[{spec['id']}] Pruefdurchlauf {p}/{passes} ({method}/{c.source}): Score {rv['score']}/10 - {rv['looks_like']}", flush=True)
        return ok

    def best_of(cs: list[Cand]) -> Cand:
        return max(enumerate(cs), key=lambda ic: ((ic[1].rv or {"score": 5})["score"], ic[0]))[1]   # bester Score, bei Gleichstand der spaetere

    if passes and review_all(first, 1):
        for p in range(2, passes + 1):
            base = best_of(scored)
            rv = base.rv
            clean = not (rv["geometry_problems"] or rv["texture_fixes"] or rv["color_fixes"])
            if rv["score"] >= rcfg["skip_above"] and clean:
                break
            if elapsed_frac(conf) > 0.7:
                print(f"[{spec['id']}] Zeitbudget fast aufgebraucht, keine weiteren Korrekturen", flush=True)
                break
            nxt, err = correct(cx, base, rv)
            if not nxt:
                print(f"[{spec['id']}] Korrektur nicht moeglich ({err}), behalte bisher bestes Ergebnis", flush=True)
                break
            review_all(nxt, p)
    else:
        scored = list(first)
    best = best_of(scored)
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
    hist = [h for h in history if h.get("method") == best.method] or history
    by_pass: dict[int, int] = {}
    for h in hist:
        by_pass[h["pass"]] = max(by_pass.get(h["pass"], 0), h["score"])
    scores = [by_pass[k] for k in sorted(by_pass)]
    meta = {
        **{k: spec[k] for k in ("id", "name", "category", "style", "description", "tags", "size_m", "materials")},
        "created": now_iso(),
        "theme": spec.get("theme"),
        "method": best.method,
        "tris": best.res["tris"], "verts": best.res["verts"], "dims": best.res["dims"],
        "poly_budget": spec["poly_budget"],
        "models": {"llm": best.mesh_model, "vision_modeller": best.source == "vision", "image": cx.images["image_model"],
                   "text_to_3d": "microsoft/trellis" if best.method == "trellis" else None,
                   "reviewer": cx.conf["nvidia"]["models"]["review"][0]},
        "review": ({"score": best.rv["score"], "looks_like": best.rv["looks_like"], "passes": len(scores) or len(history),
                    "chosen_pass": best.pass_no or None, "source": best.source, "candidates": len(hist),
                    "scores": scores, "criteria": best.rv.get("criteria") or None,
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
    global _T0
    _T0 = time.monotonic()

    status = {"ok": False, "id": spec_id}
    live.begin(spec_id, spec["name"])
    import nvidia_client
    nvidia_client.TRELLIS_HOOK = lambda k, msg: live.event("trixie", f"wartet auf den TRELLIS-Server (Versuch {k + 1})")
    try:
        cx = Ctx(conf, spec, work, outdir, None)
        tc = conf["trellis"]
        methods = (["trellis"] if tc["enabled"] else []) + (["script"] if (tc["script_fallback"] or not tc["enabled"]) else [])
        live.event("flo", "malt das Konzeptbild")
        cx.images = make_images(spec, conf, outdir, cx.texdir, textures="script" in methods)
        print(f"[{spec_id}] Bilder: {cx.images}", flush=True)
        if cx.images["concept"]:
            cx.concept_img = Image.open(outdir / "concept.webp").convert("RGB")
            if conf["review"].get("describe_concept", True):
                live.event("vera", "analysiert das Konzeptbild")
                cx.concept_desc, colors = describe_concept(cx.concept_img, spec)
                for m in spec["materials"]:
                    if m["name"] in colors:
                        m["color"] = colors[m["name"]]
                retint_all(cx, spec)
                print(f"[{spec_id}] Referenzanalyse: {cx.concept_desc[:160].replace(chr(10), ' ')}...", flush=True)

        if "trellis" in methods:
            live.event("ida", "schreibt die TRELLIS-Prompts")
            cx.trellis_prompts = make_trellis_prompts(cx)
            print(f"[{spec_id}] TRELLIS-Prompts: {cx.trellis_prompts}", flush=True)

        errors, all_history = [], []
        for method in methods:
            best, history, err = run_method(cx, method)
            all_history += history
            if best:
                finalize(cx, best, all_history)
                status = {"ok": True, "id": spec_id, "method": best.method,
                          "score": best.rv["score"] if best.rv else None, "passes": max((h["pass"] for h in history), default=0)}
                break
            errors.append(f"{method}: {err}")
            print(f"[{spec_id}] Weg '{method}' nicht erfolgreich ({err})", flush=True)
        else:
            status = {"ok": False, "id": spec_id, "error": " | ".join(errors)[-800:]}
            if len(errors) == 1 and errors[0].startswith("trellis: INFRA"):
                status["retry_later"] = True      # TRELLIS-Dienst gestoert: kein Versuch verbrauchen, spaeter erneut
    except BudgetExceeded as e:
        status = {"ok": False, "id": spec_id, "error": str(e), "retry_later": True}
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        status = {"ok": False, "id": spec_id, "error": f"{type(e).__name__}: {e}"[-800:]}
    finally:
        shutil.rmtree(work, ignore_errors=True)

    live.end(bool(status.get("ok")), status.get("score"), status.get("method"))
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
