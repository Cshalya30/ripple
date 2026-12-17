#!/usr/bin/env bash
# Read-only. Prints where you stand relative to the rollback anchors. Changes nothing.
set -u
echo "== Ripple rollback check =="
echo "Branch:        $(git rev-parse --abbrev-ref HEAD)"
echo "HEAD:          $(git log -1 --format='%h %s')"
git fetch --tags --quiet origin 2>/dev/null || echo "(could not fetch from origin; showing local state)"
for t in pre-rebrand hackathon-final; do
  if git rev-parse -q --verify "refs/tags/$t" >/dev/null; then
    echo "Tag $t:  $(git log -1 --format='%h %ad' --date=short "$t")"
  else
    echo "Tag $t:  MISSING  <-- fix before continuing"
  fi
done
for b in rebrand/main archive/hackathon-2026; do
  if git rev-parse -q --verify "refs/remotes/origin/$b" >/dev/null; then
    echo "Branch $b: present"
  else
    echo "Branch $b: not on origin"
  fi
done
if git rev-parse -q --verify refs/tags/pre-rebrand >/dev/null && git rev-parse -q --verify refs/remotes/origin/main >/dev/null; then
  n=$(git rev-list --count pre-rebrand..origin/main)
  echo "Commits on main since pre-rebrand: $n  (0 until PROMPT 10 merges)"
fi
echo "Rebrand merges on main:"
git log origin/main --merges --oneline --grep='rebrand' -5 2>/dev/null || true
echo "VITE_BRAND in env: ${VITE_BRAND:-<unset, app defaults to legacy until PROMPT 10>}"
echo "To roll back, read rebrand-kit/ROLLBACK.md (options A-E)."
