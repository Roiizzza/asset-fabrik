"""Waehlt die Specs fuer den naechsten Build-Lauf und schreibt die Matrix nach $GITHUB_OUTPUT."""
from __future__ import annotations

import argparse
import json
import os

from common import assets_created_today, cfg, inbox_glbs, my_worker, owner_slot, pending_specs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=None)
    ap.add_argument("--slot", type=int, default=0, help="Slot dieses Workflows (0 = Schluessel 1 ... 3 = Schluessel 4)")
    ap.add_argument("--active", default="1", help="Welche Schluessel gesetzt sind, z. B. 1,1,0,1")
    args = ap.parse_args()
    conf = cfg()
    b = conf["build"]

    budget_today = max(0, b["max_assets_per_day"] - assets_created_today())
    limit = min(args.max or b["max_per_run"], b["max_per_run"], budget_today)
    ready = [s for s in pending_specs() if s.get("attempts", 0) < b["queue_attempts"]]
    rank, workers = my_worker(args.slot, args.active)
    if rank < 0:                            # dieser Slot hat keinen Schluessel: nichts tun
        ready = []
    else:                                    # jede Idee gehoert genau einem aktiven Worker -> kein Doppelbau
        ready = [s for s in ready if owner_slot(s, args.active, conf) == args.slot]
    have_inbox = {s["id"] for s in ready if inbox_glbs(s["id"])}
    ready.sort(key=lambda s: (s["id"] not in have_inbox, -int(s.get("priority", 0)), s.get("attempts", 0), s.get("created", "")))
    outage = sum(1 for s in pending_specs() if "INFRA" in str(s.get("last_error", "")))
    if outage >= b.get("outage_probe_threshold", 3) and not have_inbox:
        # Ausfall-Schutz: Der TRELLIS-Dienst liefert gerade nichts. Statt viele Jobs gleichzeitig haengen zu lassen,
        # testet jeder Worker mit genau einem Asset. Sobald eins gelingt, loescht collect.py die Stoerungsmarken.
        limit = min(limit, 1)
        print(f"Ausfall-Schutz aktiv ({outage} Ideen mit Dienst-Stoerung): nur 1 Asset pro Worker als Test")
    if have_inbox:                           # Colab-Rohmodelle liegen bereit: diese zuerst, unabhaengig vom Ausfall-Schutz
        limit = max(limit, min(len(have_inbox), b["max_per_run"], budget_today))
    ids = [s["id"] for s in ready[:limit]]
    print(f"Slot {args.slot} (Rang {rank}/{workers}): {len(ready)} bereit, heute noch {budget_today} erlaubt -> baue {ids}")

    out = os.environ.get("GITHUB_OUTPUT")
    lines = [f"matrix={json.dumps({'id': ids})}", f"count={len(ids)}"]
    if out:
        with open(out, "a") as f:
            f.write("\n".join(lines) + "\n")
    else:
        print("\n".join(lines))


if __name__ == "__main__":
    main()
