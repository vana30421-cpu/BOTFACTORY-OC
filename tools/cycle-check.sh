#!/bin/sh
# Один вызов: синтаксис, тесты UI, кнопки, строка-как-функция, игры и тексты казино, ошибки D1.
OC="$(cd "$(dirname "$0")/.." && pwd)"
BF="$OC/../bf-deploy"
cd "$BF" || exit 2
echo "== syntax"; node --check creatorbot_topup_fixed.js && echo ok
echo "== ui"; node tests/creator2/ui.test.cjs | tail -1
echo "== callbacks"; node tools/audit-callbacks.cjs | tail -2
echo "== string-call"; node tools/check-string-call.cjs | tail -1
echo "== casino games"; node "$OC/tools/check-casino-games.cjs" 2>&1 | tail -1
echo "== casino texts"; node "$OC/tools/check-casino-texts.cjs" 2>&1 | tail -1
