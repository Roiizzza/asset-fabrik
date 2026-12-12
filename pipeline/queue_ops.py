"""Queue-Operation: neue Specs aus einem Verzeichnis in queue/pending uebernehmen (idempotent)."""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from common import ASSETS, QUEUE_FAILED, QUEUE_PENDING


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    args = ap.parse_args()
    src = Path(args.src)
    added = 0
    if src.is_dir():
        for p in sorted(src.glob("*.json")):
            sid = p.stem
            if (QUEUE_PENDING / p.name).exists() or (QUEUE_FAILED / p.name).exists() or (ASSETS / sid).exists():
                continue
            QUEUE_PENDING.mkdir(parents=True, exist_ok=True)
            shutil.copy(p, QUEUE_PENDING / p.name)
            added += 1
    print(f"{added} Specs in die Queue uebernommen.")


if __name__ == "__main__":
    main()
