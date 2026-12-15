"""Waehlt die Specs fuer den naechsten Build-Lauf und schreibt die Matrix nach $GITHUB_OUTPUT."""
from __future__ import annotations

import argparse
import json
import os

from common import assets_created_today, cfg, pending_specs, worker_of


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=None)
    ap.add_argument("--worker", type=int, default=0, help="Nummer dieses Workers (0 = Schluessel 1, 1 = Schluessel 2)")
    ap.add_argument("--workers", type=int, default=1, help="Anzahl aktiver Worker (2 nur, wenn der zweite Schluessel gesetzt ist)")
    args = ap.parse_args()
    conf = cfg()
    b = conf["build"]

    budget_today = max(0, b["max_assets_per_day"] - assets_created_today())
    limit = min(args.max or b["max_per_run"], b["max_per_run"], budget_today)
    ready = [s for s in pending_specs() if s.get("attempts", 0) < b["queue_attempts"]]
    if args.worker >= args.workers:         # Worker ohne eigenen Schluessel: nichts tun
        ready = []
    else:                                    # jede Idee gehoert genau einem Worker -> kein Doppelbau
        ready = [s for s in ready if worker_of(s["id"], args.workers) == args.worker]
    ready.sort(key=lambda s: (s.get("attempts", 0), s.get("created", "")))
    ids = [s["id"] for s in ready[:limit]]
    print(f"Worker {args.worker}/{args.workers}: {len(ready)} bereit, heute noch {budget_today} erlaubt -> baue {ids}")

    out = os.environ.get("GITHUB_OUTPUT")
    lines = [f"matrix={json.dumps({'id': ids})}", f"count={len(ids)}"]
    if out:
        with open(out, "a") as f:
            f.write("\n".join(lines) + "\n")
    else:
        print("\n".join(lines))


if __name__ == "__main__":
    main()
