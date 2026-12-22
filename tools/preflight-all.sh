#!/bin/sh
# Единый preflight-прогон перед деплоем BotFACTORY Creator.
# Один вызов вместо 5 ручных команд: синтаксис, казино, UI-тесты, базы.
set -e
# 0 мёртвых кнопок: callback-ack обязан вернуть missing=0
OC="$(cd "$(dirname "$0")/.." && pwd)"
BF="${BF_DIR:-$OC/../bf-deploy}"
fail=0
cd "$BF"
node --check creatorbot_topup_fixed.js && echo "1/4 syntax OK" || fail=1
node tests/creator2/ui.test.cjs 2>&1 | grep -E "^TESTS" || fail=1
node tests/casino.test.cjs 2>&1 | grep -E "^Casino tests" || fail=1
node tests/creator2/screens.test.cjs 2>&1 | grep -E "^SCREENS" || fail=1
cd "$OC"
node tools/check-casino-games.cjs | tail -1 || fail=1
node tools/leak-scan.cjs | tail -1 || fail=1
node tools/callback-ack.cjs | tail -1 || fail=1
node tools/db-integrity.cjs | tail -1 || fail=1
[ "$fail" = 0 ] && node tools/check-provider-sync.cjs
echo "PREFLIGHT: OK" || { echo "PREFLIGHT: FAIL"; exit 1; }
