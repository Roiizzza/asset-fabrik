"""Visuelle Pruefung der Vorschau durch ein Vision-Modell (optional, blockiert nie bei API-Problemen)."""
from __future__ import annotations

import base64
import io
from pathlib import Path

from PIL import Image

from common import PIPELINE
from nvidia_client import ApiError, chat, extract_json


def _data_url(png: Path) -> str:
    im = Image.open(png).convert("RGBA")
    bg = Image.new("RGBA", im.size, (214, 218, 226, 255))   # neutrales Grau statt Transparenz
    bg.alpha_composite(im)
    buf = io.BytesIO()
    bg.convert("RGB").resize((448, 448), Image.LANCZOS).save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def review_preview(png: Path, spec: dict) -> dict | None:
    """Gibt {"score": int, "looks_like": str, "problems": [str]} zurueck oder None, wenn die Pruefung nicht moeglich war."""
    prompt = (PIPELINE / "prompts" / "review.md").read_text(encoding="utf-8")
    for k, v in (("NAME", spec["name"]), ("CATEGORY", spec["category"]), ("STYLE", spec["style"]),
                 ("DESCRIPTION", spec["description"])):
        prompt = prompt.replace("{" + k + "}", str(v))
    messages = [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": _data_url(png)}},
    ]}]
    try:
        data = extract_json(chat(messages, max_tokens=4000, temperature=0.2, task="review"))
        score = int(data["score"])
        return {"score": max(1, min(10, score)), "looks_like": str(data.get("looks_like", ""))[:200],
                "problems": [str(p)[:240] for p in (data.get("problems") or [])][:5]}
    except (ApiError, ValueError, KeyError, TypeError) as e:
        print(f"[review] uebersprungen: {e}", flush=True)
        return None
