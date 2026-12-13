"""Pruefer-KI (Vision-Modell): bewertet ein Asset aus 4 Ansichten und liefert Korrekturen fuer die jeweils zustaendige KI."""
from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw

from common import HEX_RE, PIPELINE
from nvidia_client import ApiError, chat, extract_json

VIEWS = (("preview.png", "3/4"), ("view_front.png", "vorne"), ("view_side.png", "seitlich"), ("view_back.png", "hinten"))
TILE = 384


def build_sheet(build_dir: Path, concept: Image.Image | None = None) -> Image.Image:
    """4 Ansichten des Modells (2x2). Mit Konzeptbild: links eine zusaetzliche Spalte 'REFERENZ (Ziel)'."""
    off = TILE if concept is not None else 0
    sheet = Image.new("RGB", (TILE * 2 + off, TILE * 2), (214, 218, 226))
    d = ImageDraw.Draw(sheet)
    if concept is not None:
        c = concept.convert("RGB").resize((TILE, TILE), Image.LANCZOS)
        sheet.paste(c, (0, 0))
        d.rectangle([6, 6, 150, 24], fill=(150, 40, 40))
        d.text((11, 9), "REFERENZ (Ziel)", fill=(255, 255, 255))
        d.rectangle([0, TILE, TILE, TILE * 2], fill=(236, 238, 244))
        d.text((12, TILE + 12), "Links: Referenz. Rechts: gebautes Modell", fill=(40, 40, 50))
        d.text((12, TILE + 30), "in 4 Ansichten (3/4, vorne, seitlich, hinten).", fill=(40, 40, 50))
    for i, (fn, label) in enumerate(VIEWS):
        x, y = (i % 2) * TILE + off, (i // 2) * TILE
        f = build_dir / fn
        if f.exists():
            im = Image.open(f).convert("RGBA").resize((TILE, TILE), Image.LANCZOS)
            bg = Image.new("RGBA", (TILE, TILE), (214, 218, 226, 255))
            bg.alpha_composite(im)
            sheet.paste(bg.convert("RGB"), (x, y))
        d.rectangle([x + 6, y + 6, x + 78, y + 24], fill=(30, 34, 46))
        d.text((x + 11, y + 9), label, fill=(240, 240, 240))
    return sheet


def _data_url(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _clean(rv: dict, spec: dict) -> dict:
    mats = {m["name"] for m in spec["materials"]}
    tex_mats = {m["name"] for m in spec["materials"] if m.get("texture_prompt")}
    tf = [{"material": str(t.get("material", "")), "problem": str(t.get("problem", ""))[:240],
           "better_prompt": str(t.get("better_prompt", ""))[:240]}
          for t in (rv.get("texture_fixes") or []) if isinstance(t, dict)
          and str(t.get("material", "")) in tex_mats and str(t.get("better_prompt", "")).strip()][:3]
    cf = [{"material": str(c["material"]), "color": str(c["color"])}
          for c in (rv.get("color_fixes") or []) if isinstance(c, dict)
          and str(c.get("material", "")) in mats and HEX_RE.match(str(c.get("color", "")))][:3]
    score = max(1, min(10, int(rv["score"])))
    crit = {}
    for k in ("silhouette", "teile", "proportionen", "details"):
        try:
            crit[k] = max(1, min(10, int(rv[k])))
        except (KeyError, TypeError, ValueError):
            break
    if len(crit) == 4:      # Gesamtnote aus den Einzelkriterien ableiten: stabiler als eine freie Gesamtzahl
        calc = 0.35 * crit["silhouette"] + 0.25 * crit["teile"] + 0.2 * crit["proportionen"] + 0.2 * crit["details"]
        score = max(1, min(10, int(round(min(calc, score + 1.0)))))
    return {"score": score, "criteria": crit, "looks_like": str(rv.get("looks_like", ""))[:200],
            "geometry_problems": [str(p)[:300] for p in (rv.get("geometry_problems") or rv.get("problems") or [])][:6],
            "texture_fixes": tf, "color_fixes": cf}


def review_asset(build_dir: Path, spec: dict, concept: Image.Image | None = None, concept_desc: str = "") -> dict | None:
    """Gibt {"score","looks_like","geometry_problems","texture_fixes","color_fixes"} oder None zurueck (Pruefung nicht moeglich)."""
    prompt = (PIPELINE / "prompts" / "review.md").read_text(encoding="utf-8")
    mats = "; ".join(f"{m['name']} ({m['color']}{', Textur: ' + m['texture_prompt'] if m.get('texture_prompt') else ''})"
                     for m in spec["materials"])
    layout = ("Es zeigt LINKS das REFERENZBILD (Ziel) und rechts das gebaute 3D-Modell in VIER Ansichten (3/4, vorne, seitlich, hinten). Vergleiche das Modell mit der Referenz."
              if concept is not None else "Es zeigt VIER Ansichten desselben Objekts (3/4, vorne, seitlich, hinten).")
    for k, v in (("SHEET_LAYOUT", layout), ("CONCEPT", concept_desc or "(keine Analyse verfuegbar)"), ("NAME", spec["name"]), ("CATEGORY", spec["category"]), ("STYLE", spec["style"]),
                 ("DESCRIPTION", spec["description"]), ("SIZE", spec["size_m"]),
                 ("MATERIALS", mats)):
        prompt = prompt.replace("{" + k + "}", str(v))
    messages = [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": _data_url(build_sheet(build_dir, concept))}},
    ]}]
    try:
        return _clean(extract_json(chat(messages, max_tokens=6000, temperature=0.2, task="review")), spec)
    except (ApiError, ValueError, KeyError, TypeError) as e:
        print(f"[review] uebersprungen: {e}", flush=True)
        return None


def feedback_text(rv: dict) -> str:
    return "\n".join(f"- {p}" for p in rv["geometry_problems"]) or "- (keine Geometrie-Probleme)"


def describe_concept(concept: Image.Image, spec: dict) -> tuple[str, dict]:
    """Vision-KI beschreibt das Konzeptbild (Teile, Proportionen, Details, Farben) als Vorlage fuer Modellier- und Pruefer-KI.
    Gibt (Beschreibung, {materialname: "#hex"}) zurueck; bei Fehlern ("", {})."""
    prompt = (PIPELINE / "prompts" / "describe.md").read_text(encoding="utf-8")
    names = [m["name"] for m in spec["materials"]]
    prompt = (prompt.replace("{NAME}", spec["name"]).replace("{STYLE}", spec["style"])
              .replace("{MATERIALS}", ", ".join(names))
              .replace("{MATERIAL_JSON}", json.dumps({n: "#rrggbb" for n in names})))
    img = concept.convert("RGB")
    img.thumbnail((768, 768))
    messages = [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": _data_url(img)}},
    ]}]
    try:
        text = chat(messages, max_tokens=3000, temperature=0.2, task="review").strip()
    except ApiError as e:
        print(f"[describe] Referenzanalyse uebersprungen: {e}", flush=True)
        return "", {}
    colors: dict = {}
    m = re.search(r"FARBEN:\s*(\{.*?\})", text, re.S)
    if m:
        try:
            colors = {k: str(v) for k, v in json.loads(m.group(1)).items() if k in names and HEX_RE.match(str(v))}
        except ValueError:
            colors = {}
        text = text[:m.start()].strip()
    return text[:1200], colors
