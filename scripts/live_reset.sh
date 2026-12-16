#!/usr/bin/env bash
# Legt den Branch "live" neu an (ein einziger Commit mit leerer live.json). Wird woechentlich vom Keepalive-Workflow
# aufgerufen, damit die vielen kleinen Live-Updates die Historie nicht aufblaehen. Braucht GH_TOKEN und GITHUB_REPOSITORY.
set -euo pipefail
REPO="${GITHUB_REPOSITORY:?}"
BODY='{"v":1,"jobs":{},"log":[],"updated":0}'
blob=$(gh api "repos/$REPO/git/blobs" -f content="$BODY" -f encoding=utf-8 --jq .sha)
tree=$(gh api "repos/$REPO/git/trees" -f "tree[][path]=live.json" -f "tree[][mode]=100644" -f "tree[][type]=blob" -f "tree[][sha]=$blob" --jq .sha)
commit=$(gh api "repos/$REPO/git/commits" -f message="live: zurueckgesetzt" -f tree="$tree" --jq .sha)
if gh api "repos/$REPO/git/ref/heads/live" >/dev/null 2>&1; then
  gh api -X PATCH "repos/$REPO/git/refs/heads/live" -f sha="$commit" -F force=true >/dev/null
else
  gh api "repos/$REPO/git/refs" -f ref="refs/heads/live" -f sha="$commit" >/dev/null
fi
echo "Branch live zurueckgesetzt ($commit)"
