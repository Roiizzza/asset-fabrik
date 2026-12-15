#!/usr/bin/env python3
"""Uebernimmt die Auswahl (brauchbar + Kategorie) aus dem Issue-Text in docs/curated.json.
Liest den Issue-Body aus der Umgebungsvariable ISSUE_BODY (nie in die Shell interpolieren)."""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUR = ROOT / "docs" / "curated.json"
CAT = ROOT / "docs" / "catalog.json"


def main() -> int:
    body = os.environ.get("ISSUE_BODY", "")
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", body, re.S) or re.search(r"(\{.*\})", body, re.S)
    if not m:
        print("Kein JSON im Issue gefunden.")
        return 1
    try:
        changes = json.loads(m.group(1))["curate"]
    except (ValueError, KeyError, TypeError):
        print("JSON ungueltig.")
        return 1
    known = {a["id"] for a in json.loads(CAT.read_text(encoding="utf-8")).get("assets", [])}
    cur = json.loads(CUR.read_text(encoding="utf-8")) if CUR.exists() else {"version": 1, "items": {}}
    items = cur.setdefault("items", {})
    n = 0
    for aid, v in changes.items():
        if aid not in known or not re.fullmatch(r"[a-z0-9-]{1,80}", aid) or not isinstance(v, dict):
            continue
        if v.get("usable"):
            cat = re.sub(r"[^\w \-äöüÄÖÜß/&]", "", str(v.get("category", ""))).strip()[:40] or "Sonstiges"
            items[aid] = {"usable": True, "category": cat}
        else:
            items.pop(aid, None)
        n += 1
    cur["items"] = dict(sorted(items.items()))
    CUR.write_text(json.dumps(cur, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{n} Aenderungen uebernommen, {len(items)} Assets als brauchbar markiert.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
