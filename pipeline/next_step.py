"""Entscheidet, was nach einem Bau-Lauf als Naechstes passiert (Endlosschleife mit Schutzgittern).

Ausgabe nach $GITHUB_OUTPUT:  next=build | ideas | none
Regeln:
  - Tageslimit (build.max_assets_per_day) erreicht        -> none   (der Cron-Zeitplan startet morgen neu)
  - in den letzten 90 Minuten kein Asset fertig geworden  -> none   (verhindert Endlosschleife bei API-Ausfall)
  - bereit stehende Specs in der Queue                    -> build
  - Queue leer / klein                                    -> ideas
"""
from __future__ import annotations

import argparse
import os
from datetime import datetime, timedelta, timezone

from common import assets_created_today, cfg, load_catalog, my_worker, pending_specs, worker_of


def decide(slot: int = 0, active: str = "1") -> str:
    worker, workers = my_worker(slot, active)
    conf = cfg()
    b = conf["build"]
    if assets_created_today() >= b["max_assets_per_day"]:
        return "none"
    since = (datetime.now(timezone.utc) - timedelta(minutes=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not any(a["created"] >= since for a in load_catalog().get("assets", [])):
        return "none"
    pending = pending_specs()
    ready = [s for s in pending if s.get("attempts", 0) < b["queue_attempts"] and worker_of(s["id"], workers) == worker]
    if worker < 0:
        return "none"
    if ready:
        return "build"
    if len(pending) < conf["ideas"]["max_queue"]:
        return "ideas"
    return "none"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", type=int, default=0)
    ap.add_argument("--active", default="1")
    a = ap.parse_args()
    nxt = decide(a.slot, a.active)
    print(f"Naechster Schritt: {nxt}")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"next={nxt}\n")
