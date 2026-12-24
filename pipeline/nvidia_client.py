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
        body = resp.json()
        detail = body.get("detail", []) if isinstance(body, dict) else []
    except (ValueError, AttributeError):
        return False
    changed = False
    for d in detail if isinstance(detail, list) else []:
        if isinstance(d, dict) and d.get("type") == "extra_forbidden" and d.get("loc") and d["loc"][-1] in payload:
            payload.pop(d["loc"][-1])
            changed = True
    return changed


TRELLIS_HOOK = None      # optional: callable(versuch:int, meldung:str), wird vor jedem Wiederholungsversuch gerufen


def trellis_request(prompt: str, seed: int | None = None, extra: dict | None = None,
                    deadline: float | None = None, max_tries: int | None = None) -> tuple[bytes | None, str]:
    """Text-zu-3D mit TRELLIS. Gibt (glb_bytes | None, Meldung) zurueck.
    Der gehostete Dienst liefert oft HTTP 500/Timeouts: es wird mit neuem Seed und wachsender Wartezeit so lange
    wiederholt, bis `deadline` (monotonic) oder `max_tries` erreicht ist. Meldungen mit "FATAL:" sind nicht wiederholbar."""
    t = _conf["trellis"]
    if MOCK:
        from mock_data import mock_trellis
        return mock_trellis(prompt)
    base = {"mode": t["mode"], "prompt": prompt.strip()[:77], **t["extra"], **(extra or {})}
    headers = {"Authorization": f"Bearer {_key()}", "Accept": "application/json", "Content-Type": "application/json"}
    if deadline is None:
        deadline = time.monotonic() + t.get("retry_window_min", 35) * 60
    k, last = 0, "kein Versuch"
    filtered = 0
    while True:
        if k and (time.monotonic() > deadline or (max_tries and k >= max_tries)):
            break
        k += 1
        payload = {**base, "seed": random.randint(1, 2**31 - 1) if (seed is None or k > 1) else seed}
        r = None
        try:
            r = requests.post(t["url"], headers=headers, json=payload, timeout=(10, t["timeout_s"]))
            for _heal in range(2):          # abgelehnte Zusatzfelder (422) selbst entfernen
                if r.status_code == 422 and _heal_payload(payload, r):
                    base = {kk: v for kk, v in payload.items() if kk != "seed"}
                    r = requests.post(t["url"], headers=headers, json=payload, timeout=(10, t["timeout_s"]))
            poll_until = time.monotonic() + t["timeout_s"]
            while r.status_code == 202 and r.headers.get("NVCF-REQID") and time.monotonic() < poll_until:
                time.sleep(5)       # NVCF: lange Aufgaben liefern 202 + Request-ID, Ergebnis per Polling
                r = requests.get(f"{t['status_url']}/{r.headers['NVCF-REQID']}", headers=headers, timeout=(10, 60))
        except requests.RequestException as e:
            last = f"{type(e).__name__}: {str(e)[:100]}"
            r = None
        if r is not None:
            if r.status_code == 200:
                glb, note = _trellis_parse(r)
                if glb:
                    return glb, note + (f" (Versuch {k})" if k > 1 else "")
                last = note
                if "CONTENT_FILTERED" in note:
                    filtered += 1
                    if filtered >= 2:
                        return None, "FILTER: " + note
            elif r.status_code in (401, 403, 404, 410) or (r.status_code == 422):
                return None, f"FATAL: HTTP {r.status_code}: {r.text[:200]}"
            else:
                last = f"HTTP {r.status_code}: {r.text[:100]}"
        wait = min(60, 10 * k) + random.random() * 4
        if time.monotonic() + wait > deadline and k > 0:
            break
        print(f"[nvidia_client] TRELLIS Versuch {k}: {last}, neuer Versuch in {wait:.0f}s", flush=True)
        if TRELLIS_HOOK:
            try:
                TRELLIS_HOOK(k, last)
            except Exception:  # noqa: BLE001  - Anzeige darf nie stoeren
                pass
        time.sleep(wait)
    return None, f"nach {k} Versuchen kein Ergebnis: {last}"


def _trellis_parse(r) -> tuple[bytes | None, str]:
    try:
        data = r.json()
    except ValueError:
        return (r.content, "ok (roh)") if r.content[:4] == b"glTF" else (None, f"keine JSON-Antwort: {r.text[:120]}")
    b64 = _find_b64(data)
    if not b64:
        def _short(o, d=0):
            if isinstance(o, dict):
                return {k: _short(v, d + 1) for k, v in o.items()}
            if isinstance(o, list):
                return [_short(v, d + 1) for v in o[:3]]
            return (o[:60] + f"...({len(o)})") if isinstance(o, str) and len(o) > 60 else o
        return None, f"200, aber kein Modell erkannt: {json.dumps(_short(data), default=str)[:400]}"
    try:
        glb = base64.b64decode(b64.split(",")[-1])
    except ValueError:
        return None, "Base64 ungueltig"
    if glb[:4] != b"glTF":
        return None, f"Antwort ist keine GLB-Datei (Anfang: {glb[:8]!r})"
    return glb, f"GLB erhalten ({len(glb)} Bytes)"


_nv_fails = 0


def generate_trellis(prompt: str, extra: dict | None = None, deadline: float | None = None,
                     max_tries: int | None = None) -> tuple[bytes | None, str]:
    global _nv_fails
    hf_on = bool((_conf["trellis"].get("hf") or {}).get("enabled")) and not MOCK
    if hf_on and _nv_fails >= 2:
        # NVIDIA faellt gerade aus: zuerst der HF-Ersatz, NVIDIA nur noch mit einem Versuch als Gegenprobe
        from hf_trellis import hf_generate
        glb, note = hf_generate(prompt, seed=random.randint(0, 2**31 - 1))
        print(f"[nvidia_client] TRELLIS (HF-Ersatz): {note}", flush=True)
        if glb:
            return glb, note
        glb, note2 = trellis_request(prompt, extra=extra, deadline=deadline, max_tries=1)
        if glb:
            _nv_fails = 0
        print(f"[nvidia_client] TRELLIS: {note2}", flush=True)
        return glb, note2
    glb, note = trellis_request(prompt, extra=extra, deadline=deadline, max_tries=max_tries)
    print(f"[nvidia_client] TRELLIS: {note}", flush=True)
    if glb:
        _nv_fails = 0
        return glb, note
    if note.startswith("FILTER") or note.startswith("FATAL"):
        return glb, note
    _nv_fails += 1
    if hf_on:
        from hf_trellis import hf_generate
        g2, n2 = hf_generate(prompt, seed=random.randint(0, 2**31 - 1))
        print(f"[nvidia_client] TRELLIS (HF-Ersatz): {n2}", flush=True)
        if g2:
            return g2, n2
    return glb, note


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


# Woerter, die NVIDIAs Inhaltsfilter bei TRELLIS auslesen (CONTENT_FILTERED) -> harmlose Umschreibung
_SOFTEN = {"war": "battle", "weapon": "tool", "rifle": "blaster toy", "gun": "blaster toy", "pistol": "blaster toy",
           "blood": "red paint", "bloody": "red", "skull": "bone mask", "bomb": "round device", "grenade": "round device",
           "explosive": "energy", "kill": "", "dead": "old", "death": "old", "corpse": "statue", "torture": "", "murder": "",
           "assault": "heavy", "sniper": "long-range", "ammo": "cartridge box", "missile": "rocket", "nuke": "reactor",
           "dagger": "short blade", "axe": "hatchet", "executioner": "guard", "coffin": "chest", "grave": "stone", "tomb": "stone"}


def soften_prompt(prompt: str, level: int = 1) -> str:
    """level 1: kritische Woerter ersetzen; level 2: nur die ersten 4 Woerter (Grundobjekt)."""
    words = prompt.split()
    if level >= 2:
        return " ".join(words[:4])[:77]
    out = [(_SOFTEN.get(w.lower().strip(",.;"), w)) for w in words]
    return " ".join(w for w in out if w)[:77]
