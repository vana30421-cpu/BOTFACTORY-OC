#!/usr/bin/env bash
# Деплой свежего main botfactory на staging creatorbot-test + живая самопроверка.
set -euo pipefail
WORK="${WORK:-/mnt/archil/buffy/work}"
cd "$WORK"
set -a; . secrets/github.env; . secrets/cloudflare.env; set +a
curl -sL -H "Authorization: Bearer $GITHUB_TOKEN" \
  "https://api.github.com/repos/vana30421-cpu/botfactory/contents/creatorbot_topup_fixed.js?ref=main" \
  -H "Accept: application/vnd.github.raw" -o deploy_web.js
node --check deploy_web.js
npx -y wrangler@3.99.0 deploy --config wrangler.toml 2>&1 | tail -1
KEY=$(cat secrets/selfcheck.key)
curl -s -m 90 "https://creatorbot-test.vana30421.workers.dev/selfcheck?key=$KEY&nc=$RANDOM" | head -c 200
echo
