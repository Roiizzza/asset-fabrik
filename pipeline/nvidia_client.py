"""Duenner Client fuer die NVIDIA-API (Nemotron Chat + Bildgenerierung).

- Rate-Limit pro Prozess (Free-Tier: ca. 40 RPM insgesamt)
- Retry mit Backoff bei 429/5xx
- Optionaler Fallback auf OpenRouter (:free) fuer Nemotron
- MOCK=1 liefert feste Antworten fuer lokale Tests ohne API-Key
"""
from __future__ import annotations

import base64
import io
import json
import os
import random
import re
import threading
import time

import requests
from PIL import Image

from common import cfg

MOCK = os.environ.get("MOCK") == "1"


class BudgetExceeded(RuntimeError):
    pass


class ApiError(RuntimeError):
    pass


class _Limiter:
    def __init__(self, rpm: float):
        self.interval = 60.0 / max(rpm, 1)
        self.lock = threading.Lock()
        self.next_ok = 0.0
        self.calls = 0

    def wait(self, max_calls: int):
        with self.lock:
            if self.calls >= max_calls:
                raise BudgetExceeded(f"API-Call-Limit pro Prozess erreicht ({max_calls})")
            self.calls += 1
            now = time.monotonic()
            delay = max(0.0, self.next_ok - now)
            self.next_ok = max(now, self.next_ok) + self.interval
        if delay:
            time.sleep(delay)


_conf = cfg()
_limiter = _Limiter(_conf["nvidia"]["rpm_per_process"])
_dead_image_models: set[str] = set()


def _key() -> str:
    k = os.environ.get("NVIDIA_API_KEY", "").strip()
    if not k:
        raise ApiError("NVIDIA_API_KEY fehlt (GitHub Secret setzen)")
    return k


def _post(url: str, headers: dict, payload: dict, attempts: int = 5, timeout=(10, 420)) -> requests.Response:
    last = None
    for i in range(attempts):
        _limiter.wait(_conf["nvidia"]["max_calls_per_process"])
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=timeout)
        except requests.RequestException as e:  # Timeout, Verbindung
            last = f"{type(e).__name__}: {e}"
            time.sleep(min(60, 4 * 2**i) + random.random())
            continue
        if r.status_code == 429 or r.status_code >= 500:
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            retry_after = r.headers.get("Retry-After")
            wait = float(retry_after) if retry_after and retry_after.isdigit() else min(90, 6 * 2**i)
            time.sleep(wait + random.random())
            continue
        return r
    raise ApiError(f"Anfrage nach {attempts} Versuchen fehlgeschlagen: {last}")


# ----------------------------------------------------------------- Chat ----

def _chat_once(base_url: str, key: str, model: str, messages: list[dict], max_tokens: int, temperature: float,
               attempts: int = 5) -> str:
    r = _post(
        f"{base_url}/chat/completions",
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.95,
            "stream": False,
        },
        attempts=attempts,
    )
    if r.status_code != 200:
        raise ApiError(f"Chat HTTP {r.status_code}: {r.text[:300]}")
    choice = r.json()["choices"][0]
    content = (choice.get("message") or {}).get("content") or ""
    if not content.strip() and choice.get("finish_reason") == "length":
        raise ApiError("LENGTH")  # Reasoning hat alle Tokens verbraucht
    return content


LAST_MODEL = None


def chat(messages: list[dict], max_tokens: int | None = None, temperature: float | None = None, task: str = "mesh") -> str:
    """Chat-Anfrage fuer eine Aufgabe (ideas | mesh | review). Probiert die Modelle aus config nvidia.models[task]."""
    global LAST_MODEL
    if MOCK:
        from mock_data import mock_chat
        LAST_MODEL = f"mock-{task}"
        return mock_chat(messages)
    n = _conf["nvidia"]
    max_tokens = max_tokens or n["chat_max_tokens"]
    temperature = n["chat_temperature"] if temperature is None else temperature
    errors = []
    models = n["models"][task]
    for i, model in enumerate(models):
        attempts = 2 if i < len(models) - 1 else 4   # ueberlastetes Modell: schnell zum naechsten wechseln
        for mt in (max_tokens, min(max_tokens * 2, 60000)):
            try:
                text = _chat_once(n["chat_base_url"], _key(), model, messages, mt, temperature, attempts)
                if text.strip():
                    LAST_MODEL = model
                    return text
                errors.append(f"{model}: leere Antwort")
                break
            except ApiError as e:
                if str(e) == "LENGTH":
                    errors.append(f"{model}: Token-Limit, versuche mit mehr Tokens")
                    continue
                errors.append(f"{model}: {e}")
                break
            except (KeyError, ValueError) as e:
                errors.append(f"{model}: {type(e).__name__}: {e}")
                break
        print(f"[nvidia_client] Modell {model} fuer '{task}' fehlgeschlagen, naechstes ...", flush=True)
    orkey = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if orkey and task not in ("review", "vision_mesh"):
        fb = _conf["fallback"]
        print("[nvidia_client] Fallback OpenRouter", flush=True)
        text = _chat_once(fb["openrouter_url"], orkey, fb["openrouter_model"], messages, max_tokens, temperature)
        LAST_MODEL = fb["openrouter_model"]
        return text
    raise ApiError("; ".join(errors)[-600:])


def extract_code(text: str) -> str:
    m = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.S)
    return (max(m, key=len) if m else text).strip()


def extract_json(text: str):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    dec = json.JSONDecoder()
    for m in re.finditer(r"[\[{]", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
            return obj
        except json.JSONDecodeError:
            continue
    raise ValueError("Kein JSON in der Modellantwort gefunden")


# ---------------------------------------------------------------- Bilder ---

def _find_b64(obj, depth=0) -> str | None:
    """Sucht rekursiv den ersten langen Base64-String in einer JSON-Antwort."""
    if depth > 4:
        return None
    if isinstance(obj, str):
        return obj if len(obj) > 2000 and re.fullmatch(r"[A-Za-z0-9+/=\s]+", obj[:200]) else None
    if isinstance(obj, dict):
        for k in ("base64", "b64_json", "image", "data"):
            if k in obj:
                r = _find_b64(obj[k], depth + 1)
                if r:
                    return r
        for v in obj.values():
            r = _find_b64(v, depth + 1)
            if r:
                return r
    if isinstance(obj, list):
        for v in obj:
            r = _find_b64(v, depth + 1)
            if r:
                return r
    return None


def _parse_image_response(data: dict) -> bytes | None:
    if isinstance(data.get("artifacts"), list) and data["artifacts"]:
        a = data["artifacts"][0]
        if a.get("finishReason") not in (None, "SUCCESS"):
            return None
    b64 = _find_b64(data)
    if not b64:
        return None
    raw = base64.b64decode(b64.split(",")[-1])
    return raw


def image_payload(model: dict, prompt: str, seed: int | None = None) -> dict:
    n = _conf["nvidia"]
    payload = {"prompt": prompt, "width": n["image_size"], "height": n["image_size"], **model.get("extra", {})}
    if model.get("send_seed", True):
        payload["seed"] = random.randint(1, 2**31 - 1) if seed is None else seed
    return payload


def _heal_payload(payload: dict, resp) -> bool:
    """Entfernt Felder, die die API mit 422/extra_forbidden ablehnt. True, wenn etwas geaendert wurde."""
    try:
        detail = resp.json().get("detail", [])
    except ValueError:
        return False
    changed = False
    for d in detail if isinstance(detail, list) else []:
        if d.get("type") == "extra_forbidden" and d.get("loc") and d["loc"][-1] in payload:
            payload.pop(d["loc"][-1])
            changed = True
    return changed


def trellis_request(prompt: str, seed: int | None = None) -> tuple[bytes | None, str]:
    """Text-zu-3D mit TRELLIS. Gibt (glb_bytes | None, Meldung) zurueck."""
    t = _conf["trellis"]
    if MOCK:
        from mock_data import mock_trellis
        return mock_trellis(prompt)
    payload = {"mode": t["mode"], "prompt": prompt.strip()[:77],
               "seed": random.randint(1, 2**31 - 1) if seed is None else seed, **t["extra"]}
    headers = {"Authorization": f"Bearer {_key()}", "Accept": "application/json", "Content-Type": "application/json"}
    deadline = time.monotonic() + t["timeout_s"]
    r = None
    tries = int(t.get("attempts", 5))
    for k in range(tries):
        # Der gehostete TRELLIS-Dienst antwortet oft mit HTTP 500; ein neuer Versuch mit neuem Seed klappt haeufig.
        payload["seed"] = random.randint(1, 2**31 - 1)
        try:
            r = _post(t["url"], headers, payload, attempts=1, timeout=(10, t["timeout_s"]))
        except ApiError as e:
            r = None
            last = f"Anfrage fehlgeschlagen: {e}"
        else:
            if r.status_code == 422 and _heal_payload(payload, r):
                continue
            if r.status_code < 500 and r.status_code != 429:
                break
            last = f"HTTP {r.status_code}: {r.text[:120]}"
        if k < tries - 1:
            print(f"[nvidia_client] TRELLIS Versuch {k + 1}/{tries}: {last}, neuer Versuch", flush=True)
            time.sleep(min(45, 8 * (k + 1)) + random.random() * 3)
    if r is None or r.status_code >= 500 or r.status_code == 429:
        return None, f"nach {tries} Versuchen kein Ergebnis: {last}"
    # NVCF: lange Aufgaben liefern 202 + Request-ID, Ergebnis per Polling abholen
    while r.status_code == 202 and r.headers.get("NVCF-REQID") and time.monotonic() < deadline:
        time.sleep(5)
        r = requests.get(f"{t['status_url']}/{r.headers['NVCF-REQID']}", headers=headers, timeout=(10, 60))
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}: {r.text[:200]}"
    try:
        data = r.json()
    except ValueError:
        return (r.content, "ok (roh)") if r.content[:4] == b"glTF" else (None, f"keine JSON-Antwort: {r.text[:120]}")
    b64 = _find_b64(data)
    if not b64:
        return None, f"200, aber kein Modell erkannt: {list(data.keys()) if isinstance(data, dict) else type(data)}"
    glb = base64.b64decode(b64.split(",")[-1])
    if glb[:4] != b"glTF":
        return None, f"Antwort ist keine GLB-Datei (Anfang: {glb[:8]!r})"
    return glb, f"GLB erhalten ({len(glb)} Bytes)"


def generate_trellis(prompt: str) -> bytes | None:
    glb, note = trellis_request(prompt)
    print(f"[nvidia_client] TRELLIS: {note}", flush=True)
    return glb


def working_image_models() -> list[str]:
    return [m["id"] for m in _conf["nvidia"]["image_models"] if m["id"] not in _dead_image_models]


def generate_image(prompt: str, size: int, seed: int | None = None) -> Image.Image | None:
    """Gibt ein PIL-Bild (size x size) zurueck oder None, wenn kein Modell verfuegbar ist."""
    if MOCK:
        from mock_data import mock_image
        return mock_image(prompt, size)
    n = _conf["nvidia"]
    for m in n["image_models"]:
        mid = m["id"]
        if mid in _dead_image_models:
            continue
        payload = image_payload(m, prompt, seed)
        try:
            r = _post(
                f"{n['image_base_url']}/{mid}",
                {"Authorization": f"Bearer {_key()}", "Accept": "application/json", "Content-Type": "application/json"},
                payload,
                attempts=3,
                timeout=(10, 180),
            )
        except ApiError as e:
            print(f"[nvidia_client] Bildmodell {mid}: {e}", flush=True)
            continue
        if r.status_code in (400, 401, 402, 403, 404, 410, 422):
            print(f"[nvidia_client] Bildmodell {mid} nicht nutzbar (HTTP {r.status_code}): {r.text[:160]}", flush=True)
            _dead_image_models.add(mid)
            continue
        if r.status_code != 200:
            continue
        raw = _parse_image_response(r.json())
        if not raw:
            print(f"[nvidia_client] Bildmodell {mid}: unbekanntes Antwortformat", flush=True)
            _dead_image_models.add(mid)
            continue
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        return img.resize((size, size), Image.LANCZOS)
    return None
