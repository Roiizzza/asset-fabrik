"""Diagnose: welche Modelle erreicht dein NVIDIA-Key? Schreibt eine Tabelle (auch in den Step-Summary)."""
from __future__ import annotations

import os
import sys
import time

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

    models = []
    for lst in conf["models"].values():
        for m in lst:
            if m not in models:
                models.append(m)
    chat_ok = False
    for m in models:
        try:
            r = requests.post(f"{conf['chat_base_url']}/chat/completions", headers=h, timeout=240, json={
                "model": m, "max_tokens": 400, "messages": [{"role": "user", "content": "Sag nur: ok"}]})
            rows.append((m, "chat", r.status_code, r.text[:100].replace("\n", " ") if not r.ok else "ok"))
            chat_ok = chat_ok or r.ok
        except Exception as e:  # noqa: BLE001
            rows.append((m, "chat", "ERR", str(e)[:100]))

    from nvidia_client import _parse_image_response, image_payload
    for m in conf["image_models"]:
        try:
            r = requests.post(f"{conf['image_base_url']}/{m['id']}", headers=h, timeout=180,
                              json=image_payload(m, "a small wooden stool, game asset, plain background"))
            if r.ok:
                raw = _parse_image_response(r.json())
                note = f"Bild erhalten ({len(raw)} Bytes)" if raw else f"200, aber kein Bild erkannt: {list(r.json().keys())}"
            else:
                note = r.text[:120].replace("\n", " ")
            rows.append((m["id"], "image", r.status_code, note))
        except Exception as e:  # noqa: BLE001
            rows.append((m["id"], "image", "ERR", str(e)[:100]))

    # TRELLIS (Text-zu-3D)
    try:
        from nvidia_client import trellis_request
        t0 = time.time()
        glb, note = trellis_request("low-poly stylized wooden stool", max_tries=3)
        from hf_trellis import hf_generate
        gh, nh = hf_generate("medieval wooden barrel with iron bands", seed=3, timeout=300)
        rows.append(("hf-ersatz", "text-to-3d", 200 if gh else "FEHLER", nh[:250]))
        for pr in [] and ["hand-painted medieval map war table oak raised rim iron brackets legs", "zero-g repair tug with twin thrusters and hull panels"]:
            g2, n2 = trellis_request(pr, max_tries=3)
            rows.append(("trellis:" + pr[:30], "text-to-3d", 200 if g2 else "FEHLER", n2[:200]))
        rows.append(("microsoft/trellis", "text-to-3d", 200 if glb else "FEHLER", f"{note} ({time.time() - t0:.0f} s)"))
    except Exception as e:  # noqa: BLE001
        rows.append(("microsoft/trellis", "text-to-3d", "ERR", str(e)[:120]))

    md = ["| Modell | Typ | HTTP | Hinweis |", "|---|---|---|---|"]
    md += [f"| `{a}` | {b} | {c} | {d} |" for a, b, c, d in rows]
    text = "\n".join(md)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("## NVIDIA-Probe\n" + text + "\n")
    return 0 if chat_ok else 1


if __name__ == "__main__":
    sys.exit(main())
