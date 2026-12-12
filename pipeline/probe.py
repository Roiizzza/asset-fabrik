"""Diagnose: welche Modelle erreicht dein NVIDIA-Key? Schreibt eine Tabelle (auch in den Step-Summary)."""
from __future__ import annotations

import os
import sys

import requests

from common import cfg


def main() -> int:
    conf = cfg()["nvidia"]
    key = os.environ.get("NVIDIA_API_KEY", "")
    rows = []
    if not key:
        print("NVIDIA_API_KEY fehlt")
        return 1
    h = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "Accept": "application/json"}

    r = requests.post(f"{conf['chat_base_url']}/chat/completions", headers=h, timeout=180, json={
        "model": conf["chat_model"], "max_tokens": 300, "messages": [{"role": "user", "content": "Sag nur: ok"}]})
    rows.append((conf["chat_model"], "chat", r.status_code, r.text[:100].replace("\n", " ")))

    for m in conf["image_models"]:
        try:
            r = requests.post(f"{conf['image_base_url']}/{m['id']}", headers=h, timeout=120, json={
                "prompt": "a small wooden stool, game asset", "width": 1024, "height": 1024, "seed": 1, **m.get("extra", {})})
            keys = list(r.json().keys()) if r.ok else r.text[:100].replace("\n", " ")
            rows.append((m["id"], "image", r.status_code, keys))
        except Exception as e:  # noqa: BLE001
            rows.append((m["id"], "image", "ERR", str(e)[:100]))

    md = ["| Modell | Typ | HTTP | Hinweis |", "|---|---|---|---|"]
    md += [f"| `{a}` | {b} | {c} | {d} |" for a, b, c, d in rows]
    text = "\n".join(md)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("## NVIDIA-Probe\n" + text + "\n")
    return 0 if rows[0][2] == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
