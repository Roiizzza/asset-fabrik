"""Stufe 1: Nemotron erfindet neue Asset-Specs. Schreibt JSON-Dateien in --out."""
from __future__ import annotations

import argparse
import collections
import os
import random
import sys

from common import (DOCS, PIPELINE, read_json, assets_created_today, cfg, is_duplicate, known_names, load_catalog, now_iso,
                    pending_specs, slugify, validate_spec, write_json)
from nvidia_client import chat, extract_json


def pick_categories(conf: dict, count: int, cats: list[str] | None = None) -> list[str]:
    """Bevorzugt Kategorien, die im Katalog bisher am seltensten vorkommen."""
    cats = cats or conf["ideas"]["categories"]
    counts = collections.Counter(a["category"] for a in load_catalog().get("assets", []))
    counts.update(s["category"] for s in pending_specs())
    ranked = sorted(cats, key=lambda c: (counts[c], random.random()))
    return ranked[: max(count, 4)]


def main() -> int:
    import live
    live.begin('ideas', 'neue Ideen')
    live.event('ida', 'sammelt neue Asset-Ideen')
    try:
        return _main()
    finally:
        live.clear_job()


def _main() -> int:
    import live
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--count", type=int, default=None)
    ap.add_argument("--brief", default=os.environ.get("IDEAS_BRIEF", ""), help="Auftrag vom Nutzer (hat Vorrang, umgeht Queue-Limit)")
    args = ap.parse_args()
    brief = " ".join(args.brief.split())[:300]

    conf = cfg()
    count = args.count or conf["ideas"]["per_run"]

    if not brief and assets_created_today() >= conf["build"]["max_assets_per_day"]:
        print("Tageslimit erreicht, keine neuen Ideen.")
        return 0

    jobs = [(None, count)] if brief else [(None, count)] + [(k, v.get("per_run", 4)) for k, v in (conf.get("themes") or {}).items()]
    total = 0
    for theme_key, n in jobs:
        total += gen(conf, args, brief, theme_key, n, live)
    print(f"{total} neue Ideen insgesamt.")
    return 0


def gen(conf: dict, args, brief: str, theme_key: str | None, count: int, live) -> int:
    th = (conf.get("themes") or {}).get(theme_key) if theme_key else None
    if th:
        mine = [s for s in pending_specs() if s.get("theme") == theme_key]
        if len(mine) >= th.get("max_queue", 10):
            print(f"Paket {th['name']}: Queue voll.")
            return 0
        live.event("ida", f"plant Paket {th['name']}")
    elif not brief and len([s for s in pending_specs() if not s.get("theme")]) >= conf["ideas"]["max_queue"]:
        print("Queue (gemischt) ist voll, keine neuen Allrounder-Ideen.")
        return 0
    existing = known_names()
    recent = existing[-150:]
    prompt = (PIPELINE / "prompts" / "ideas.md").read_text(encoding="utf-8")
    ok = (read_json(DOCS / "curated.json", {}) or {}).get("items", {})
    liked = [f"- {a['name']} ({ok[a['id']]['category']})" for a in load_catalog().get("assets", []) if a["id"] in ok][-40:]
    prompt = (prompt.replace("{COUNT}", str(count))
              .replace("{CATEGORIES}", ", ".join(pick_categories(conf, count, th["categories"] if th else None)))
              .replace("{STYLES}", th["style"] if th else ", ".join(random.sample(conf["ideas"]["styles"], 4)))
              .replace("{LIKED}", "\n".join(liked) or "(noch nichts markiert)")
              .replace("{EXISTING}", "\n".join(f"- {n}" for n in recent) or "(noch nichts)"))

    if th:
        prompt = (f"THEMEN-PAKET \"{th['name']}\": Alle {count} Assets gehoeren zu EINEM verkaufsfertigen Paket mit einheitlichem Stil. "
                  f"Stil: {th['style']}. Look: {th['look']}. Nutze nur diese Kategorien: {', '.join(th['categories'])}. "
                  f"Variiere die Objekte (kein Duplikat zu schon vorhandenen) und halte den Stil strikt ein.\n\n") + prompt
    if brief:
        live.event("ida", "bearbeitet deinen Auftrag")
        prompt = (f"AUFTRAG DES CHEFS (hat Vorrang vor allen Vorgaben unten, bleibe aber bei einzelnen, aus Primitiven baubaren Objekten):\n"
                  f"\"{brief}\"\nLiefere genau {count} Assets, die diesen Auftrag erfuellen. Waehle die passende Kategorie je Asset selbst "
                  f"aus: {', '.join(conf['ideas']['categories'])}.\n\n") + prompt
    text = chat([{"role": "user", "content": prompt}], temperature=0.9, task="ideas")
    try:
        items = extract_json(text)
    except ValueError as e:
        print(f"Fehler: {e}\n---\n{text[:500]}", file=sys.stderr)
        return 0
    if isinstance(items, dict):
        items = items.get("assets") or items.get("ideas") or [items]

    written = 0
    taken = list(existing)
    for raw in items:
        try:
            spec = validate_spec(raw, conf)
        except ValueError as e:
            print(f"verworfen: {e}")
            continue
        if is_duplicate(spec["name"], taken):
            print(f"Duplikat verworfen: {spec['name']}")
            continue
        taken.append(spec["name"])
        spec["id"] = slugify(spec["name"])
        spec["created"] = now_iso()
        spec["attempts"] = 0
        if th:
            spec["theme"] = theme_key
            spec["style"] = th["style"]
            if spec["category"] not in th["categories"]:
                spec["category"] = th["categories"][0]
        if brief:
            spec["priority"] = 1
            spec["order"] = brief[:120]
        write_json(__import__("pathlib").Path(args.out) / f"{spec['id']}.json", spec)
        written += 1
        print(f"Idee: {spec['name']} ({spec['category']})")
    return written


if __name__ == "__main__":
    sys.exit(main())
