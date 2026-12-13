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


_review_calls = 0


def mock_chat(messages):
    text = messages[-1]["content"]
    if isinstance(text, list):
        text = " ".join(p.get("text", "") for p in text if p.get("type") == "text")
    global _review_calls
    if "Referenzbild-Analyse" in text:
        return "Mock: Hocker mit rundem Sitz, vier Beinen, Querstreben.\nFARBEN: {\"wood\": \"#a0522d\", \"metal\": \"#8899aa\", \"bogus\": \"zzz\"}"
    if "Du bist Prueferin" in text:
        _review_calls += 1
        if _review_calls % 2 == 1:
            return json.dumps({"score": 5, "silhouette": 4, "teile": 5, "proportionen": 5, "details": 4, "looks_like": "mock: Klotz", "geometry_problems": ["Mock: Beine verlaengern"],
                               "texture_fixes": [{"material": "wood", "problem": "zu dunkel", "better_prompt": "light oak planks, seamless"}],
                               "color_fixes": []})
        return json.dumps({"score": 8, "silhouette": 8, "teile": 8, "proportionen": 8, "details": 7, "looks_like": "mock: Hocker", "geometry_problems": [], "texture_fixes": [], "color_fixes": []})
    if "Kurz-Prompt fuer Text-zu-3D" in text or "Du schreibst den Kurz-Prompt" in text:
        return json.dumps({"trellis_prompt": "mock improved low-poly object, clear shape"})
    if "Eine Pruefer-KI hat dein 3D-Asset" in text:
        return "```python\n" + _SCRIPTS["stool"] + "\n```"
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


def mock_trellis(prompt):
    """Minimales, gueltiges GLB (Wuerfel mit abgeschraegter Spitze) fuer Tests ohne API."""
    import os
    import struct
    if os.environ.get("MOCK_TRELLIS_FAIL") == "1":
        return None, "Mock: simulierter Ausfall"
    v = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1), (0, 0, 2.2)]
    idx = [0, 2, 1, 0, 3, 2, 0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7, 4, 5, 8, 5, 6, 8, 6, 7, 8, 7, 4, 8]
    pos = b"".join(struct.pack("<fff", *p) for p in v)
    ind = b"".join(struct.pack("<H", i) for i in idx)
    ind += b"\x00" * ((4 - len(ind) % 4) % 4)
    buf = pos + ind
    j = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.2, 0.6, 0.9, 1], "metallicFactor": 0, "roughnessFactor": 0.8}}],
         "buffers": [{"byteLength": len(buf)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos), "target": 34962},
                         {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx) * 2, "target": 34963}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(v), "type": "VEC3",
                        "min": [-1, -1, -1], "max": [1, 1, 2.2]},
                       {"bufferView": 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"}]}
    js = json.dumps(j).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(buf)
    glb = (b"glTF" + struct.pack("<II", 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js
           + struct.pack("<II", len(buf), 0x004E4942) + buf)
    return glb, f"Mock-GLB ({len(glb)} Bytes)"
