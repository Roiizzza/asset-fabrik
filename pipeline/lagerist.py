"""Lagerist: haelt die Inventar-Datenbank aktuell, prueft Ordnung und baut den Gesamt-Download.

  python lagerist.py            -> docs/inventory.json + docs/inventory.csv (+ Ordnungs-Bericht)
  python lagerist.py --zip PFAD -> zusaetzlich ZIP mit allen Modellen (GLB) + Inventar (fuer den Pages-Build)
"""
from __future__ import annotations

import argparse
import csv
import io
import zipfile
from collections import Counter, defaultdict

from common import ASSETS, DOCS, cfg, now_iso, read_json, write_json

COLS = ["id", "name", "paket", "kategorie", "stil", "dreiecke", "abmessungen_m", "score", "brauchbar",
        "erstellt", "methode", "tags", "glb", "fbx", "vorschau"]


def theme_name(conf: dict, slug) -> str:
    return (conf.get("themes") or {}).get(slug, {}).get("name") or "Allrounder"


def _score(m: dict):
    r = m.get("review") or {}
    return r.get("score") or r.get("total")


def run() -> dict:
    conf = cfg()
    curated = read_json(DOCS / "curated.json") or {}
    ok_ids = {k for k, v in (curated.get("items") or {}).items() if v.get("usable")}
    items, problems, seen = [], [], defaultdict(list)
    for mp in sorted(ASSETS.glob("*/meta.json")):
        m = read_json(mp)
        if not m:
            problems.append({"id": mp.parent.name, "problem": "meta.json unlesbar"})
            continue
        d = mp.parent
        files = {k: f"assets/{d.name}/{v}" for k, v in m.get("files", {}).items()}
        for k in ("glb", "preview"):
            if k not in files or not (d / m["files"][k]).exists():
                problems.append({"id": m["id"], "problem": f"Datei fehlt: {k}"})
        seen[m["name"].strip().lower()].append(m["id"])
        items.append({
            "id": m["id"], "name": m["name"], "theme": m.get("theme"), "paket": theme_name(conf, m.get("theme")),
            "category": m["category"], "style": m.get("style", ""), "tris": m.get("tris", 0), "dims": m.get("dims", []),
            "score": _score(m), "usable": m["id"] in ok_ids, "created": m["created"], "method": m.get("method", ""),
            "tags": m.get("tags", []), "files": files, "bytes": m.get("bytes", {}),
        })
    for name, ids in seen.items():
        if len(ids) > 1:
            problems.append({"id": ids[0], "problem": f"Doppelter Name '{name}': {', '.join(ids)}"})
    items.sort(key=lambda a: (a["paket"], a["category"], a["name"].lower()))
    by_pack: dict = defaultdict(Counter)
    for a in items:
        by_pack[a["paket"]][a["category"]] += 1
    inv = {
        "generated": now_iso(), "count": len(items), "usable": sum(a["usable"] for a in items),
        "triangles": sum(a["tris"] for a in items),
        "by_pack": {p: {"count": sum(c.values()), "categories": dict(c.most_common())} for p, c in sorted(by_pack.items())},
        "problems": problems, "items": items,
    }
    write_json(DOCS / "inventory.json", inv)
    buf = io.StringIO(); w = csv.writer(buf, delimiter=";"); w.writerow(COLS)
    for a in items:
        w.writerow([a["id"], a["name"], a["paket"], a["category"], a["style"], a["tris"], "x".join(map(str, a["dims"])),
                    a["score"] or "", "ja" if a["usable"] else "", a["created"], a["method"], ",".join(a["tags"]),
                    a["files"].get("glb", ""), a["files"].get("fbx", ""), a["files"].get("preview", "")])
    (DOCS / "inventory.csv").write_text("\ufeff" + buf.getvalue(), encoding="utf-8")
    print(f"Lagerist: {len(items)} Assets, {len(problems)} Auffaelligkeiten.")
    return inv


def make_zip(path: str, inv: dict) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        for fn in ("inventory.csv", "inventory.json"):
            z.write(DOCS / fn, fn)
        z.writestr("LICENSE.txt", str(cfg().get("license", "")))
        for a in inv["items"]:
            base = f"{a['paket']}/{a['category']}/{a['id']}".replace(" ", "_")
            for ext in ("glb", "fbx"):
                f = DOCS / a["files"].get(ext, "-")
                if f.is_file():
                    z.write(f, f"{base}.{ext}")
    print(f"ZIP: {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--zip", default="")
    a = ap.parse_args(); inv = run()
    if a.zip:
        make_zip(a.zip, inv)
