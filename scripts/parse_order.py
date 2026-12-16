"""Liest den Auftrag aus dem Issue-Text (ISSUE_BODY), bereinigt ihn und schreibt count/brief nach GITHUB_OUTPUT."""
import json, os, re, sys, uuid

body = os.environ.get("ISSUE_BODY", "")
m = re.search(r"```json\s*(\{.*?\})\s*```", body, re.S)
try:
    order = json.loads(m.group(1))["order"]
except Exception:
    print("Kein gueltiger Auftrag im Issue.", file=sys.stderr)
    sys.exit(1)
text = re.sub(r"[\x00-\x1f\x7f]+", " ", str(order.get("text", ""))).strip()[:300]
cat = re.sub(r"[^a-z\-]", "", str(order.get("category", "")).lower())[:30]
try:
    count = max(1, min(12, int(order.get("count", 3))))
except Exception:
    count = 3
if len(text) < 3:
    print("Auftrag zu kurz.", file=sys.stderr)
    sys.exit(1)
brief = text + (f" (Kategorie: {cat})" if cat else "")
out = os.environ.get("GITHUB_OUTPUT")
if out:
    d = uuid.uuid4().hex
    with open(out, "a", encoding="utf-8") as f:
        f.write(f"count={count}\nbrief<<{d}\n{brief}\n{d}\n")
print(count, brief)
