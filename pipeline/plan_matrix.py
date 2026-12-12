"""Waehlt die Specs fuer den naechsten Build-Lauf und schreibt die Matrix nach $GITHUB_OUTPUT."""
from __future__ import annotations

import argparse
import json
import os

from common import assets_created_today, cfg, pending_specs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=None)
    args = ap.parse_args()
    conf = cfg()
    b = conf["build"]

    budget_today = max(0, b["max_assets_per_day"] - assets_created_today())
    limit = min(args.max or b["max_per_run"], b["max_per_run"], budget_today)
    ready = [s for s in pending_specs() if s.get("attempts", 0) < b["queue_attempts"]]
    ready.sort(key=lambda s: (s.get("attempts", 0), s.get("created", "")))
    ids = [s["id"] for s in ready[:limit]]
    print(f"Warteschlange: {len(ready)} bereit, heute noch {budget_today} erlaubt -> baue {ids}")

    out = os.environ.get("GITHUB_OUTPUT")
    lines = [f"matrix={json.dumps({'id': ids})}", f"count={len(ids)}"]
    if out:
        with open(out, "a") as f:
            f.write("\n".join(lines) + "\n")
    else:
        print("\n".join(lines))


if __name__ == "__main__":
    main()
