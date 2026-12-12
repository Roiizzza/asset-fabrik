"""Automatische Qualitaetspruefung (ohne Bildverstaendnis, rein regelbasiert)."""
from __future__ import annotations

import ast
import json
import struct
from pathlib import Path

from PIL import Image

ALLOWED_IMPORTS = {"math", "random", "colorsys", "itertools", "bpy", "bmesh", "mathutils"}
FORBIDDEN_NAMES = {"open", "exec", "eval", "compile", "__import__", "input", "globals", "locals", "getattr",
                   "setattr", "delattr", "vars", "breakpoint", "exit", "quit"}


def check_script(code: str) -> list[str]:
    """Statische Pruefung des vom Modell erzeugten Skripts (Defense in depth)."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"SyntaxError: {e}"]
    problems = []
    has_build = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] not in ALLOWED_IMPORTS:
                    problems.append(f"Import nicht erlaubt: {a.name}")
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                problems.append(f"Import nicht erlaubt: {node.module}")
        elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            problems.append(f"Name nicht erlaubt: {node.id}")
        elif isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            problems.append(f"Dunder-Zugriff nicht erlaubt: {node.attr}")
        elif isinstance(node, ast.FunctionDef) and node.name == "build" and not node.args.args:
            has_build = True
    if not has_build:
        problems.append("Es gibt keine Funktion build() ohne Argumente")
    return problems


def glb_stats(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("keine gueltige GLB-Datei")
    version, _length = struct.unpack("<II", data[4:12])
    if version != 2:
        raise ValueError(f"glTF-Version {version}")
    clen, ctype = struct.unpack("<II", data[12:20])
    if ctype != 0x4E4F534A:
        raise ValueError("JSON-Chunk fehlt")
    j = json.loads(data[20:20 + clen])
    meshes = j.get("meshes", [])
    accessors = j.get("accessors", [])
    tris = 0
    for m in meshes:
        for p in m.get("primitives", []):
            if p.get("mode", 4) != 4:
                continue
            idx = p.get("indices")
            if idx is not None:
                tris += accessors[idx]["count"] // 3
            else:
                tris += accessors[p["attributes"]["POSITION"]]["count"] // 3
    return {"meshes": len(meshes), "tris": tris, "materials": len(j.get("materials", [])),
            "textures": len(j.get("textures", [])), "bytes": len(data)}


def check_outputs(outdir: Path, spec: dict, build_result: dict, conf: dict) -> list[str]:
    b = conf["build"]
    problems = []
    glb = outdir / "model.glb"
    prev = outdir / "preview.webp"
    if not glb.exists():
        return ["model.glb fehlt"]
    try:
        st = glb_stats(glb)
    except Exception as e:  # noqa: BLE001
        return [f"GLB ungueltig: {e}"]
    if st["meshes"] < 1 or st["tris"] < 12:
        problems.append("GLB enthaelt (fast) keine Geometrie")
    if st["bytes"] > b["max_glb_mb"] * 1024 * 1024:
        problems.append(f"GLB zu gross: {st['bytes'] / 1e6:.1f} MB > {b['max_glb_mb']} MB")
    limit = min(b["max_tris"], int(spec["poly_budget"] * b["tris_over_budget_factor"]))
    if st["tris"] > limit:
        problems.append(f"Zu viele Dreiecke: {st['tris']} > {limit} (Budget {spec['poly_budget']}). Vereinfache: weniger Segmente/Teile.")
    dims = build_result.get("dims") or [0, 0, 0]
    if min(dims) <= 0.001:
        problems.append(f"Degenerierte Abmessungen: {dims}")
    if not prev.exists():
        problems.append("preview.webp fehlt")
    else:
        im = Image.open(prev).convert("RGBA")
        a = im.getchannel("A")
        px = a.getdata()
        covered = sum(1 for v in px if v > 20) / (im.width * im.height)
        if covered < 0.03:
            problems.append(f"Vorschau zeigt fast nichts (Deckung {covered:.1%}): Objekt zu klein oder leer.")
        elif covered > 0.9:
            problems.append("Vorschau komplett gefuellt: Objekt zu gross im Bild.")
        else:
            rgb = im.convert("RGB")
            lum = sum(sum(p) / 3 for p, v in zip(rgb.getdata(), px) if v > 20) / max(1, sum(1 for v in px if v > 20))
            if lum < 12:
                problems.append("Vorschau praktisch schwarz (Materialien/Farben pruefen).")
    return problems
