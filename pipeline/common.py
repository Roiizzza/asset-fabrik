"""Gemeinsame Hilfsfunktionen: Pfade, Config, Slugs, Spec-Validierung, Katalog."""
from __future__ import annotations

import difflib
import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PIPELINE = ROOT / "pipeline"
QUEUE_PENDING = ROOT / "queue" / "pending"
QUEUE_FAILED = ROOT / "queue" / "failed"
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
CATALOG = DOCS / "catalog.json"

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def cfg() -> dict:
    with open(PIPELINE / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def slugify(text: str, sep: str = "-") -> str:
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", sep, text).strip(sep).lower()
    return text[:48] or "asset"


def read_json(path: Path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.replace(path)


def load_catalog() -> dict:
    return read_json(CATALOG, {"generated": None, "count": 0, "categories": {}, "assets": []})


def pending_specs() -> list[dict]:
    out = []
    for p in sorted(QUEUE_PENDING.glob("*.json")):
        d = read_json(p)
        if d:
            out.append(d)
    return out


def known_names() -> list[str]:
    names = [a["name"] for a in load_catalog().get("assets", [])]
    names += [s["name"] for s in pending_specs()]
    return names


def is_duplicate(name: str, existing: list[str], threshold: float = 0.86) -> bool:
    n = slugify(name)
    for e in existing:
        s = slugify(e)
        if n == s or difflib.SequenceMatcher(None, n, s).ratio() >= threshold:
            return True
    return False


def assets_created_today() -> int:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return sum(1 for a in load_catalog().get("assets", []) if str(a.get("created", "")).startswith(today))


def _num(v, lo, hi, default):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, v))


def validate_spec(raw: dict, conf: dict) -> dict:
    """Normalisiert eine vom Modell gelieferte Spec oder wirft ValueError."""
    if not isinstance(raw, dict):
        raise ValueError("Spec ist kein Objekt")
    name = str(raw.get("name", "")).strip()
    if len(name) < 3:
        raise ValueError("name fehlt")
    categories = conf["ideas"]["categories"]
    category = str(raw.get("category", "props")).strip().lower()
    if category not in categories:
        category = "props"

    size = raw.get("size_m") or [1, 1, 1]
    if not (isinstance(size, (list, tuple)) and len(size) == 3):
        size = [1, 1, 1]
    size = [round(_num(s, 0.05, 30, 1.0), 3) for s in size]  # breite, tiefe, hoehe

    materials = []
    seen = set()
    for m in (raw.get("materials") or [])[:3]:
        if not isinstance(m, dict):
            continue
        key = slugify(m.get("name", ""), "_")
        if not key or key in seen:
            continue
        seen.add(key)
        color = str(m.get("color", "#888888"))
        if not HEX_RE.match(color):
            color = "#888888"
        mat = {
            "name": key,
            "color": color,
            "roughness": round(_num(m.get("roughness"), 0, 1, 0.7), 2),
            "metallic": round(_num(m.get("metallic"), 0, 1, 0.0), 2),
        }
        tp = str(m.get("texture_prompt", "")).strip()
        if tp:
            mat["texture_prompt"] = tp[:300]
        materials.append(mat)
    if not materials:
        materials = [{"name": "base", "color": "#9a9a9a", "roughness": 0.7, "metallic": 0.0}]

    tags = [slugify(t) for t in (raw.get("tags") or []) if str(t).strip()][:8]
    spec = {
        "id": slugify(raw.get("id") or name),
        "name": name[:60],
        "category": category,
        "style": str(raw.get("style", "low-poly stylized"))[:60],
        "description": str(raw.get("description", ""))[:400],
        "tags": tags,
        "poly_budget": int(_num(raw.get("poly_budget"), 200, conf["build"]["max_tris"], 3000)),
        "size_m": size,
        "materials": materials,
        "image_prompt": str(raw.get("image_prompt", name))[:400],
        "trellis_prompt": str(raw.get("trellis_prompt") or f"{raw.get('style', 'low-poly stylized')} {name}").strip()[:77],
        "build_notes": str(raw.get("build_notes", ""))[:1200],
    }
    return spec


def worker_slots(active: str) -> list[int]:
    """'1,1,0,1' (Schluessel 1-4 gesetzt?) -> aktive Slots [0, 1, 3]."""
    flags = [x.strip() for x in str(active).split(",") if x.strip() != ""]
    return [i for i, f in enumerate(flags) if f == "1"] or [0]


def my_worker(slot: int, active: str) -> tuple[int, int]:
    """(Rang dieses Slots unter den aktiven, Anzahl aktiver). Rang -1, wenn der Slot keinen Schluessel hat."""
    act = worker_slots(active)
    return (act.index(slot) if slot in act else -1), len(act)


def worker_of(spec_id: str, workers: int) -> int:
    """Stabile Zuteilung einer Idee zu einem aktiven Worker. Verhindert Doppelarbeit."""
    import hashlib
    return int(hashlib.sha1(spec_id.encode()).hexdigest(), 16) % max(workers, 1)


def theme_slots(conf: dict | None = None) -> dict[int, str]:
    """{Slot-Index: Themen-Kuerzel} aus config.themes (Slot 'A' -> 0 ...)."""
    conf = conf or cfg()
    return {ord(str(v.get("slot", "")).upper()[:1] or "?") - 65: k for k, v in (conf.get("themes") or {}).items()}


def owner_slot(spec: dict, active: str, conf: dict | None = None) -> int:
    """Welcher Slot baut diese Idee? Themen-Ideen gehen an den Themen-Slot (wenn er einen Schluessel hat),
    alle anderen werden stabil auf die nicht zugewiesenen aktiven Slots verteilt."""
    conf = conf or cfg()
    act = worker_slots(active)
    ts = theme_slots(conf)
    by_theme = {v: k for k, v in ts.items() if k in act}
    th = spec.get("theme")
    if th in by_theme:
        return by_theme[th]
    free = [s for s in act if s not in by_theme.values()] or act
    return free[worker_of(spec["id"], len(free))]


INBOX = ROOT / "inbox"


def inbox_glbs(spec_id: str) -> list[Path]:
    """Vorgefertigte TRELLIS-Rohmodelle (z. B. aus dem Colab-Notebook): inbox/<id>__<n>.glb"""
    return sorted(INBOX.glob(f"{spec_id}__*.glb"))
