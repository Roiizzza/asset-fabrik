"""Entscheidet, was nach einem Bau-Lauf als Naechstes passiert (Endlosschleife mit Schutzgittern).

Ausgabe nach $GITHUB_OUTPUT:  next=build | ideas | none   und   wait=<Sekunden Wartezeit vor dem naechsten Start>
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


def decide(slot: int = 0, active: str = "1") -> tuple[str, int]:
    """Gibt (naechster Schritt, Wartezeit in Sekunden) zurueck."""
    worker, workers = my_worker(slot, active)
    conf = cfg()
    b = conf["build"]
    if worker < 0 or assets_created_today() >= b["max_assets_per_day"]:
        return "none", 0
    now = datetime.now(timezone.utc)
    stamp = lambda m: (now - timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ")
    created = [a["created"] for a in load_catalog().get("assets", [])]
    wait = 0
    if not any(c >= stamp(90) for c in created):
        # Kein Fortschritt: meist ist die TRELLIS/Bild-API gestoert. Nicht aufgeben, sondern mit Wartezeit weiterprobieren
        # (Schutz vor Dauerschleife: nach loop_give_up_hours ohne neues Asset endet die Kette; der Cron/ein Klick startet neu).
        if not any(c >= stamp(60 * b.get("loop_give_up_hours", 12)) for c in created):
            return "none", 0
        wait = int(b.get("loop_idle_wait_s", 600))
    pending = pending_specs()
    ready = [s for s in pending if s.get("attempts", 0) < b["queue_attempts"] and worker_of(s["id"], workers) == worker]
    if ready:
        return "build", wait
    if len(pending) < conf["ideas"]["max_queue"]:
        return "ideas", 0
    return "none", 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", type=int, default=0)
    ap.add_argument("--active", default="1")
    a = ap.parse_args()
    nxt, wait = decide(a.slot, a.active)
    print(f"Naechster Schritt: {nxt} (Wartezeit {wait}s)")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"next={nxt}\nwait={wait}\n")
