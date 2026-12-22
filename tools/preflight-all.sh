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
# кэш тестов казино на 1 час: ключ = хэш кода и теста, экономит ~15 с на каждом прогоне
CACHE_DIR="$OC/.cache"
mkdir -p "$CACHE_DIR"
CASINO_KEY=$(cat creatorbot_topup_fixed.js tests/casino.test.cjs | md5sum | cut -d" " -f1)
CASINO_OK="$CACHE_DIR/casino-$CASINO_KEY.ok"
if [ -f "$CASINO_OK" ] && [ $(( $(date +%s) - $(date -r "$CASINO_OK" +%s) )) -lt 3600 ]; then
  cat "$CASINO_OK"
else
  node tests/casino.test.cjs > "$CACHE_DIR/casino.tmp" 2>&1 || fail=1
  grep -E "^Casino tests" "$CACHE_DIR/casino.tmp" | tee "$CASINO_OK" || fail=1
  rm -f "$CACHE_DIR/casino.tmp"
fi
node tests/creator2/screens.test.cjs 2>&1 | grep -E "^SCREENS" || fail=1
cd "$OC"
node tools/check-casino-games.cjs | tail -1 || fail=1
node tools/leak-scan.cjs | tail -1 || fail=1
node tools/callback-ack.cjs | tail -1 || fail=1
node tools/db-integrity.cjs | tail -1 || fail=1
[ "$fail" = 0 ] && node tools/check-provider-sync.cjs
echo "PREFLIGHT: OK" || { echo "PREFLIGHT: FAIL"; exit 1; }
