#!/usr/bin/env bash
# Oeffnet (oder kommentiert) ein Issue bei Fehlern, ohne Duplikate zu erzeugen.
# Aufruf: scripts/open_issue.sh "Titel" "Text"   (benoetigt GH_TOKEN)
set -euo pipefail
title="$1"; body="$2"
run_url="${GITHUB_SERVER_URL:-https://github.com}/${GITHUB_REPOSITORY:-}/actions/runs/${GITHUB_RUN_ID:-}"
existing=$(gh issue list --state open --search "\"$title\" in:title" --json number --jq '.[0].number' || true)
if [ -n "$existing" ]; then
  gh issue comment "$existing" --body "$body ($run_url)"
else
  gh issue create --title "$title" --body "$body

Lauf: $run_url"
fi
