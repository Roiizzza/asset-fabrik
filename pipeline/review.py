"""Pruefer-KI (Vision-Modell): bewertet ein Asset aus 4 Ansichten und liefert Korrekturen fuer die jeweils zustaendige KI."""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw

from common import HEX_RE, PIPELINE
from nvidia_client import ApiError, chat, extract_json

VIEWS = (("preview.png", "3/4"), ("view_front.png", "vorne"), ("view_side.png", "seitlich"), ("view_back.png", "hinten"))
TILE = 384


def build_sheet(build_dir: Path) -> Image.Image:
    sheet = Image.new("RGB", (TILE * 2, TILE * 2), (214, 218, 226))
    d = ImageDraw.Draw(sheet)
    for i, (fn, label) in enumerate(VIEWS):
        x, y = (i % 2) * TILE, (i // 2) * TILE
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
    return {"score": max(1, min(10, int(rv["score"]))), "looks_like": str(rv.get("looks_like", ""))[:200],
            "geometry_problems": [str(p)[:300] for p in (rv.get("geometry_problems") or rv.get("problems") or [])][:6],
            "texture_fixes": tf, "color_fixes": cf}


def review_asset(build_dir: Path, spec: dict) -> dict | None:
    """Gibt {"score","looks_like","geometry_problems","texture_fixes","color_fixes"} oder None zurueck (Pruefung nicht moeglich)."""
    prompt = (PIPELINE / "prompts" / "review.md").read_text(encoding="utf-8")
    mats = "; ".join(f"{m['name']} ({m['color']}{', Textur: ' + m['texture_prompt'] if m.get('texture_prompt') else ''})"
                     for m in spec["materials"])
    for k, v in (("NAME", spec["name"]), ("CATEGORY", spec["category"]), ("STYLE", spec["style"]),
                 ("DESCRIPTION", spec["description"]), ("SIZE", spec["size_m"]),
                 ("BUILD_NOTES", spec.get("build_notes", "")), ("MATERIALS", mats)):
        prompt = prompt.replace("{" + k + "}", str(v))
    messages = [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": _data_url(build_sheet(build_dir))}},
    ]}]
    try:
        return _clean(extract_json(chat(messages, max_tokens=6000, temperature=0.2, task="review")), spec)
    except (ApiError, ValueError, KeyError, TypeError) as e:
        print(f"[review] uebersprungen: {e}", flush=True)
        return None


def feedback_text(rv: dict) -> str:
    return "\n".join(f"- {p}" for p in rv["geometry_problems"]) or "- (keine Geometrie-Probleme)"
