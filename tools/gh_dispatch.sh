#!/usr/bin/env bash
# Dispatch the 15-minute workflows on demand.
# Why: GitHub drops or delays scheduled cron runs on this repo (observed 2026-12-31:
# department-orchestrator ran at 03:53, 23:35, 18:04 instead of every 15 minutes,
# so workforce-activity-watch reported "orchestrator cycle is fresh :: age=133 min").
# Buffy's own 15-minute watcher calls this script, so the cycle is real every 15 minutes.
set -u
TOKEN="${GITHUB_TOKEN:-$(grep -o 'ghp_[A-Za-z0-9]*' /mnt/archil/buffy/work/secrets/github.env 2>/dev/null | head -1)}"
REPO="${REPO:-vana30421-cpu/BOTFACTORY-OC}"
REF="${REF:-main}"
WF="${*:-department-orchestrator-15min.yml dept-parallel-cycle.yml self-improve-15min.yml cycle-watchdog-15min.yml}"

[ -z "$TOKEN" ] && { echo "no token"; exit 2; }
fail=0
for w in $WF; do
  code=$(curl -s -o /dev/null -w "%{http_code}" -m 20 -X POST \
    -H "Authorization: token $TOKEN" -H "Accept: application/vnd.github+json" \
    "https://api.github.com/repos/$REPO/actions/workflows/$w/dispatches" \
    -d "{\"ref\":\"$REF\"}")
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) dispatch $w -> $code"
  [ "$code" = "204" ] || fail=1
done
exit $fail
