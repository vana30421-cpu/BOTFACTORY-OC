#!/bin/bash
# Один шаг: подтянуть main botfactory, проверить, выложить на staging creatorbot-test.
set -e
cd "$(dirname "$0")/../../bf-deploy"
T=$(grep -o 'gh[pous]_[A-Za-z0-9_]*' ../secrets/github.env | head -1)
git fetch -q "https://x-access-token:$T@github.com/vana30421-cpu/botfactory.git" main
git reset -q --hard FETCH_HEAD
node --check creatorbot_topup_fixed.js
node tests/creator2/ui.test.cjs
set -a; . ../secrets/cloudflare.env; set +a
npx --yes wrangler@3 deploy --config wrangler.staging.toml 2>&1 | tail -3
sleep 10
curl -s https://creatorbot-test.vana30421.workers.dev/health
