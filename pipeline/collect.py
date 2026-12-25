"""Uebernimmt Build-Ergebnisse ins Repo und baut docs/catalog.json neu (idempotent)."""
from __future__ import annotations

import argparse
import shutil
from collections import Counter
from pathlib import Path

from common import inbox_glbs, DOCS, ASSETS, CATALOG, QUEUE_FAILED, QUEUE_PENDING, cfg, now_iso, read_json, write_json

COPY = ("model.glb", "model.fbx", "preview.webp", "concept.webp", "script.py", "meta.json")


def rebuild_catalog() -> dict:
    assets = []
    for meta_path in ASSETS.glob("*/meta.json"):
        m = read_json(meta_path)
        if not m:
            continue
        d = meta_path.parent.name
        assets.append({
            "id": m["id"], "name": m["name"], "category": m["category"], "style": m.get("style", ""), "theme": m.get("theme"),
            "description": m.get("description", ""), "tags": m.get("tags", []), "tris": m.get("tris", 0),
            "dims": m.get("dims", []), "created": m["created"], "method": m.get("method", "script"),
            "materials": [x["name"] for x in m.get("materials", [])],
            "files": {k: f"assets/{d}/{v}" for k, v in m.get("files", {}).items()},
            "bytes": m.get("bytes", {}),
            "review": m.get("review"),
        })
    assets.sort(key=lambda a: a["created"], reverse=True)
    cat = {
        "generated": now_iso(),
        "count": len(assets),
        "categories": dict(Counter(a["category"] for a in assets).most_common()),
        "license": cfg()["license"],
        "assets": assets,
    }
    write_json(CATALOG, cat)
    return cat


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifacts", required=True, help="Verzeichnis mit einem Unterordner pro Build-Artifact")
    args = ap.parse_args()
    max_attempts = cfg()["build"]["queue_attempts"]

    ok = failed = 0
    for status_path in sorted(Path(args.artifacts).glob("**/status.json")):
        st = read_json(status_path) or {}
        sid = st.get("id") or status_path.parent.name
        src = status_path.parent
        pending = QUEUE_PENDING / f"{sid}.json"
        for f in inbox_glbs(sid):      # Rohmodelle sind verbraucht (ob Erfolg oder nicht)
            f.unlink(missing_ok=True)
        if st.get("ok") and (src / "model.glb").exists():
            dst = ASSETS / sid
            shutil.rmtree(dst, ignore_errors=True)
            dst.mkdir(parents=True)
            for n in COPY:
                if (src / n).exists():
                    shutil.copy(src / n, dst / n)
            pending.unlink(missing_ok=True)
            ok += 1
        else:
            spec = read_json(pending)
            if not spec:
                continue
            if not st.get("retry_later"):
                spec["attempts"] = spec.get("attempts", 0) + 1
            spec["last_error"] = st.get("error", "unbekannt")
            if spec["attempts"] >= max_attempts:
                write_json(QUEUE_FAILED / f"{sid}.json", spec)
                pending.unlink(missing_ok=True)
            else:
                write_json(pending, spec)
            failed += 1
    if ok:      # Dienst funktioniert wieder: alte Stoerungsmeldungen loeschen, damit der Ausfall-Schutz in plan_matrix greift/endet
        for f in QUEUE_PENDING.glob("*.json"):
            s = read_json(f)
            if s and "INFRA" in str(s.get("last_error", "")):
                s.pop("last_error", None)
                write_json(f, s)
    cat = rebuild_catalog()
    try:
        import lagerist
        lagerist.run()
    except Exception as e:  # noqa: BLE001
        print(f"Lagerist-Fehler: {e}")
    try:
        from status import build as build_status
        write_json(DOCS / "status.json", build_status())
    except Exception as e:  # noqa: BLE001
        print(f"status.json nicht geschrieben: {e}")
    print(f"{ok} Assets uebernommen, {failed} fehlgeschlagen, Katalog: {cat['count']} Assets.")


if __name__ == "__main__":
    main()
