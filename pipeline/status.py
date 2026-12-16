"""Schreibt docs/status.json: Warteschlange, Tageszaehler, TRELLIS-Gesundheit, letzte Assets (fuer die Buero-Ansicht)."""
from __future__ import annotations

from datetime import datetime, timezone

from common import DOCS, QUEUE_FAILED, assets_created_today, cfg, load_catalog, pending_specs, write_json


def build() -> dict:
    pend = pending_specs()
    outage = sum(1 for s in pend if "INFRA" in str(s.get("last_error", "")))
    assets = sorted(load_catalog().get("assets", []), key=lambda a: a["created"])
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    t_today = [a for a in assets if a["created"][:10] == today]
    return {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pending": len(pend), "failed": len(list(QUEUE_FAILED.glob("*.json"))),
        "today": assets_created_today(), "cap": cfg()["build"]["max_assets_per_day"],
        "trellis": {"state": "stoerung" if outage >= 3 else "ok", "affected": outage},
        "ai_today": {
            "flo": len(t_today),
            "trixie": sum(1 for a in t_today if a.get("method") == "trellis"),
            "vera": sum((a.get("review") or {}).get("candidates", 1) for a in t_today),
            "ida": len(pend),
        },
        "themes": [{"slot": v.get("slot", "?"), "slug": k, "name": v["name"],
                    "assets": sum(1 for a in assets if a.get("theme") == k),
                    "pending": sum(1 for s in pend if s.get("theme") == k)} for k, v in (cfg().get("themes") or {}).items()],
        "total": len(assets),
        "recent": [{"id": a["id"], "name": a["name"], "score": (a.get("review") or {}).get("score"),
                    "method": a.get("method"), "created": a["created"]} for a in assets[-8:]][::-1],
    }


if __name__ == "__main__":
    write_json(DOCS / "status.json", build())
    print("status.json geschrieben")
