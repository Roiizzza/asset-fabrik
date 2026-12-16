"""Live-Status fuer die Buero-Ansicht auf der Website.

Die Pipeline meldet, welche KI gerade was tut. Die Meldungen landen in `live.json` auf dem Branch `live`
(Contents-API, optimistische Sperre ueber die Datei-SHA). Die Website liest sie direkt von der GitHub-API.
Alles hier ist Best-Effort: Fehler werden verschluckt und nie die Pipeline beeinflussen.

Umgebung: LIVE_TOKEN (= github.token), LIVE_REPO (owner/repo), LIVE_SLOT (A-D oder 'ideas')."""
from __future__ import annotations

import base64
import json
import os
import random
import time
from datetime import datetime, timezone

import requests

API = "https://api.github.com"
STALE_S = 15 * 60       # Eintraege ohne Lebenszeichen gelten nach 15 min als verwaist
BRANCH = "live"
_ctx: dict = {"asset": None, "name": None}


def _on() -> bool:
    return bool(os.environ.get("LIVE_TOKEN") and os.environ.get("LIVE_REPO")) and not os.environ.get("MOCK")


def _now() -> float:
    return time.time()


def _hdr() -> dict:
    return {"Authorization": f"Bearer {os.environ['LIVE_TOKEN']}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"}


def _update(mutate) -> None:
    if not _on():
        return
    url = f"{API}/repos/{os.environ['LIVE_REPO']}/contents/live.json"
    for attempt in range(6):
        try:
            r = requests.get(url, headers=_hdr(), params={"ref": BRANCH}, timeout=8)
            if r.status_code == 404:
                return                      # Branch/Datei fehlt: Live-Anzeige nicht eingerichtet
            r.raise_for_status()
            meta = r.json()
            data = json.loads(base64.b64decode(meta["content"]).decode("utf-8") or "{}")
            data.setdefault("jobs", {})
            data.setdefault("log", [])
            mutate(data)
            cutoff = _now() - STALE_S
            data["jobs"] = {k: v for k, v in data["jobs"].items() if v.get("ts", 0) >= cutoff}
            data["updated"] = _now()
            body = {"message": "live", "branch": BRANCH, "sha": meta["sha"],
                    "content": base64.b64encode(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()).decode()}
            p = requests.put(url, headers=_hdr(), json=body, timeout=8)
            if p.status_code in (409, 422):        # jemand war schneller: neu lesen und erneut versuchen
                time.sleep(random.uniform(0.2, 1.2) * (attempt + 1))
                continue
            return
        except (requests.RequestException, ValueError, KeyError):
            time.sleep(random.uniform(0.3, 1.0))
    return


def begin(asset_id: str, name: str) -> None:
    _ctx["asset"], _ctx["name"] = asset_id, name


def event(actor: str, task: str, asset_id: str | None = None, name: str | None = None) -> None:
    """actor: ida | flo | vera | trixie | kimi"""
    aid = asset_id or _ctx["asset"] or "?"
    nm = name or _ctx["name"] or aid
    slot = os.environ.get("LIVE_SLOT", "?")

    def m(d: dict) -> None:
        old = d["jobs"].get(aid) or {}
        d["jobs"][aid] = {"actor": actor, "task": task, "asset": nm, "slot": slot, "ts": _now(),
                          "since": old.get("since", _now()) if old.get("actor") == actor and old.get("task") == task else _now()}
    _update(m)


def end(ok: bool, score: int | None = None, method: str | None = None, asset_id: str | None = None) -> None:
    aid = asset_id or _ctx["asset"] or "?"
    nm = _ctx["name"] or aid
    slot = os.environ.get("LIVE_SLOT", "?")

    def m(d: dict) -> None:
        d["jobs"].pop(aid, None)
        d["log"] = (d["log"] + [{"t": _now(), "asset": nm, "ok": ok, "score": score, "method": method, "slot": slot}])[-20:]
    _update(m)


def clear_job(asset_id: str | None = None) -> None:
    aid = asset_id or _ctx["asset"] or "?"
    _update(lambda d: d["jobs"].pop(aid, None))
