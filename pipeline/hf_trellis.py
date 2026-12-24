"""Ersatzweg fuer TRELLIS: oeffentliche Hugging-Face-Spaces (Text-zu-3D) per gradio_client.
Wird nur genutzt, wenn der NVIDIA-Endpunkt ausfaellt. Anonym (kleines ZeroGPU-Kontingent), es wird kein Token an die fremden Spaces gesendet."""
from __future__ import annotations

import os
import threading
import time

from common import cfg


def _call(space: str, prompt: str, seed: int, steps: int, out: dict) -> None:
    try:
        from gradio_client import Client
        # bewusst OHNE Token: die Spaces gehoeren Dritten, ihnen wird kein Schluessel geschickt
        c = Client(space, verbose=False)
        try:
            c.predict(api_name="/start_session")
        except Exception:  # noqa: BLE001
            pass
        c.predict(prompt, seed, 7.5, steps, 3.0, steps, api_name="/text_to_3d")
        r = c.predict(0.95, 1024, api_name="/extract_glb")
        path = r[0] if isinstance(r, (list, tuple)) else r
        if isinstance(path, dict):
            path = path.get("value") or path.get("path")
        data = open(path, "rb").read()
        if data[:4] != b"glTF":
            out["err"] = f"keine GLB (Anfang {data[:8]!r})"
        else:
            out["glb"] = data
    except Exception as e:  # noqa: BLE001
        out["err"] = f"{type(e).__name__}: {str(e)[:160]}"


def hf_generate(prompt: str, seed: int = 0, timeout: int = 420) -> tuple[bytes | None, str]:
    h = cfg()["trellis"].get("hf") or {}
    notes = []
    for space in h.get("spaces", []):
        out: dict = {}
        t = threading.Thread(target=_call, args=(space, prompt, seed, h.get("steps", 12), out), daemon=True)
        t0 = time.monotonic(); t.start(); t.join(timeout)
        if out.get("glb"):
            return out["glb"], f"HF {space}: GLB ({len(out['glb'])} Bytes, {time.monotonic() - t0:.0f}s)"
        notes.append(f"{space}: {out.get('err', 'Zeitueberschreitung')}")
        print(f"[hf_trellis] {notes[-1]}", flush=True)
    return None, "HF-Ersatz fehlgeschlagen: " + " | ".join(notes)[:300]
