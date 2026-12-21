#!/usr/bin/env bash
# Деплой свежего main botfactory на staging creatorbot-test + живая самопроверка.
# Каждый деплой пишется в ai/memory/deploy-log.md: коммит main, версия воркера, результат selfcheck.
set -euo pipefail
WORK="${WORK:-/mnt/archil/buffy/work}"
cd "$WORK"
set -a; . secrets/github.env; . secrets/cloudflare.env; set +a
COMMIT=$(curl -sL -H "Authorization: Bearer $GITHUB_TOKEN" \
  "https://api.github.com/repos/vana30421-cpu/botfactory/commits/main" | sed -n 's/.*"sha": *"\([0-9a-f]\{40\}\)".*/\1/p' | head -1 | cut -c1-7)
curl -sL -H "Authorization: Bearer $GITHUB_TOKEN" \
  "https://api.github.com/repos/vana30421-cpu/botfactory/contents/creatorbot_topup_fixed.js?ref=main" \
  -H "Accept: application/vnd.github.raw" -o deploy_web.js
node --check deploy_web.js
WRANGLER_OUT=$(npx -y wrangler@3.99.0 deploy --config wrangler.toml 2>&1 | tail -3)
echo "$WRANGLER_OUT" | tail -1
VERSION=$(echo "$WRANGLER_OUT" | sed -n 's/.*Version ID: *\([0-9a-f-]*\).*/\1/p' | tail -1)
[ -z "$VERSION" ] && VERSION=$(curl -sL -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/workers/scripts/creatorbot-test/deployments" \
  | sed -n 's/.*"id": *"\([0-9a-f-]\{36\}\)".*/\1/p' | head -1)
KEY=$(cat secrets/selfcheck.key)
SELF=$(curl -s -m 90 "https://creatorbot-test.vana30421.workers.dev/selfcheck?key=$KEY&nc=$RANDOM")
echo "$SELF" | head -c 200
echo
RESULT=$(echo "$SELF" | sed -n 's/.*"okCount":\([0-9]*\).*"failedCount":\([0-9]*\).*/\1\/\2/p' | head -1)
[ -z "$RESULT" ] && RESULT="?"
LOG=botfactory-oc/ai/memory/deploy-log.md
mkdir -p "$(dirname "$LOG")"
[ -f "$LOG" ] || printf '# Журнал деплоев staging creatorbot-test\n\n| Время МСК | Коммит main | Версия | selfcheck ok/fail |\n|---|---|---|---|\n' > "$LOG"
printf '| %s | %s | %s | %s |\n' "$(TZ=Europe/Moscow date '+%Y-%m-%d %H:%M')" "$COMMIT" "$VERSION" "$RESULT" >> "$LOG"
