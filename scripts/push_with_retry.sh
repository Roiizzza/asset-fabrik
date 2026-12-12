#!/usr/bin/env bash
# Fuehrt einen idempotenten Befehl auf dem aktuellen Stand des Default-Branches aus und pusht das Ergebnis.
# Bei Push-Konflikten (parallele Workflows) wird alles auf origin zurueckgesetzt und der Befehl erneut ausgefuehrt.
# Aufruf: scripts/push_with_retry.sh "Commit-Nachricht" befehl arg...
set -euo pipefail
msg="$1"; shift
branch="${GITHUB_REF_NAME:-main}"
git config user.name "asset-forge[bot]"
git config user.email "asset-forge[bot]@users.noreply.github.com"

for i in 1 2 3 4 5; do
  git fetch --quiet origin "$branch"
  git reset --hard --quiet "origin/$branch"
  "$@"
  git add -A
  if git diff --cached --quiet; then
    echo "Keine Aenderungen."
    exit 0
  fi
  git commit --quiet -m "$msg"
  if git push --quiet origin "HEAD:$branch"; then
    echo "Push erfolgreich (Versuch $i)."
    exit 0
  fi
  echo "Push abgelehnt, neuer Versuch ($i/5)..."
  sleep $((RANDOM % 10 + 5))
done
echo "Push nach 5 Versuchen fehlgeschlagen." >&2
exit 1
