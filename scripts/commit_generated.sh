#!/usr/bin/env bash
# Commit a single generated file. Never force-push or override a user's edits.
set -euo pipefail
file="$1"
message="$2"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -- "$file"
if git diff --cached --quiet; then
  echo "No changes in $file"
  exit 0
fi
git commit -m "$message"
for attempt in 1 2 3; do
  # If a concurrent human edit conflicts, fail safely instead of overwriting.
  if ! git pull --rebase origin main; then
    git rebase --abort || true
    echo "Rebase failed. Review competing changes and run again."
    exit 1
  fi
  if git push origin HEAD:main; then
    exit 0
  fi
  sleep "$((attempt * 2))"
done
echo "Unable to push generated $file. Check write permissions and branch protection."
exit 1
