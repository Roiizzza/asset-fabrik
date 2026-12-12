"""Erzeugt ein ZIP-Paket (Standard: Assets der letzten 7 Tage) fuer ein GitHub Release."""
from __future__ import annotations

import argparse
import os
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from common import DOCS, ROOT, load_catalog


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--out", default="dist")
    args = ap.parse_args()

    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=args.days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = [a for a in load_catalog().get("assets", []) if a["created"] >= since]
    iso = now.isocalendar()
    tag = f"pack-{iso.year}-W{iso.week:02d}"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    zip_path = out / f"{tag}.zip"

    if items:
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for a in items:
                for key in ("glb", "fbx", "preview"):
                    rel = a["files"].get(key)
                    if rel:
                        z.write(DOCS / rel, f"{a['category']}/{a['id']}/{Path(rel).name}")
            z.writestr("README.txt",
                       f"{len(items)} Assets, Stand {now:%Y-%m-%d}.\n"
                       "Godot 4: .glb direkt ins Projekt ziehen.\n"
                       "Unity: .fbx ziehen (oder .glb mit dem Paket glTFast).\n"
                       "Einheit: 1 = 1 Meter. Ursprung am Boden, mittig.\n")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    lines = [f"tag={tag}", f"count={len(items)}", f"zip={zip_path}"]
    if gh_out:
        with open(gh_out, "a") as f:
            f.write("\n".join(lines) + "\n")
    print("\n".join(lines), f"(Root: {ROOT})")


if __name__ == "__main__":
    main()
