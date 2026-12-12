"""Feste Antworten fuer lokale Tests (MOCK=1), damit die Pipeline ohne API-Key laeuft."""
from __future__ import annotations

import json
import random

from PIL import Image, ImageDraw

_NAMES = [
    ("Wooden Stool", "furniture"), ("Iron Lantern", "props"), ("Crystal Obelisk", "sci-fi"),
    ("Stone Well", "architecture"), ("Mushroom Hut", "nature"), ("Treasure Chest", "containers"),
]

_SCRIPTS = {
    "stool": '''
def build():
    box("seat", (0.4, 0.4, 0.05), (0, 0, 0.45), mat="wood")
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder("leg", 0.03, 0.45, (sx * 0.16, sy * 0.16, 0.225), vertices=8, mat="wood")
    torus("ring", 0.2, 0.012, (0, 0, 0.2), mat="metal")
''',
    "lantern": '''
def build():
    cylinder("base", 0.12, 0.04, (0, 0, 0.02), vertices=12, mat="metal")
    cylinder("glass", 0.09, 0.22, (0, 0, 0.15), vertices=12, mat="metal")
    cone("roof", 0.14, 0.0, 0.1, (0, 0, 0.31), vertices=12, mat="metal")
    torus("handle", 0.07, 0.008, (0, 0, 0.37), rot=(90, 0, 0), mat="metal")
''',
}


def mock_chat(messages):
    text = messages[-1]["content"]
    if isinstance(text, list):
        text = " ".join(p.get("text", "") for p in text if p.get("type") == "text")
    if "Du pruefst die Vorschau" in text:
        return json.dumps({"score": 7, "looks_like": "mock", "problems": []})
    if "Asset-Fabrik" in text:
        picks = random.sample(_NAMES, 3)
        out = []
        for n, c in picks:
            out.append({
                "name": n, "category": c, "style": "low-poly stylized", "description": f"Mock: {n}",
                "tags": ["mock", c], "poly_budget": 1500, "size_m": [0.5, 0.5, 0.6],
                "materials": [
                    {"name": "wood", "color": "#8b5a2b", "roughness": 0.8, "metallic": 0.0, "texture_prompt": "seamless wood planks"},
                    {"name": "metal", "color": "#9aa3ad", "roughness": 0.4, "metallic": 0.9},
                ],
                "image_prompt": f"{n}, game asset", "build_notes": "mock",
            })
        return "Hier:\n" + json.dumps(out)
    key = "lantern" if "lantern" in text.lower() else "stool"
    if "Dein bisheriges Skript" in text:
        key = "stool"
    return "```python\n" + _SCRIPTS[key] + "\n```"


def mock_image(prompt: str, size: int) -> Image.Image:
    rnd = random.Random(prompt)
    im = Image.new("RGB", (size, size), (rnd.randint(60, 200), rnd.randint(60, 200), rnd.randint(60, 200)))
    d = ImageDraw.Draw(im)
    for _ in range(40):
        x, y = rnd.randint(0, size), rnd.randint(0, size)
        d.rectangle([x, y, x + rnd.randint(10, 80), y + rnd.randint(4, 30)],
                    fill=(rnd.randint(40, 220), rnd.randint(40, 220), rnd.randint(40, 220)))
    return im
