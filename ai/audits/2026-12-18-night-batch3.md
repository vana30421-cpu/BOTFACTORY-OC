# Ночной аудит Creator — Batch 3

Дата: 2026-12-18. База: `botfactory` main (batch 2 sync). Staging: `creatorbot-test`.

## Исправлено (4)

1. **Инвест-начисления: защита от NaN в балансе** (`creatorbot_topup_fixed.js` ~5335, `processInvestAccrualsV2`)
   - `Number(dep.percent)`/`amount` могли быть NaN и ломать баланс.
   - Добавлена проверка конечности и положительности перед расчётом прибыли.
   - Отдел: инвестиции/финансы. Приоритет: P1.

2. **PR-крон: один битый ряд не роняет всю проверку отписок** (~5371, `handlePRCron`)
   - `JSON.parse(row.data)` без try мог остановить цикл для всех пользователей.
   - Обёрнуто в try/catch с continue; проверка объекта.
   - Отдел: PR/подписки. Приоритет: P2.

3. **Вывод средств: `withdrawHistory` может быть undefined** (~21170)
   - `target.withdrawHistory.filter(...)` падал при отсутствии массива.
   - Использован безопасный `_wh`.
   - Отдел: платежи/вывод. Приоритет: P2.

4. **Creatory unfreeze: `config` может отсутствовать** (~48695, `cronCreatoryUnsubCheck`)
   - Обращение к `.config.CREATORY_BALANCE` падало при отсутствии config.
   - Добавлена инициализация объекта.
   - Отдел: Creatory/ОП. Приоритет: P3.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `3ec335d9-f75d-46ba-a20f-bb3e49d18d9a`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).

## Осталось

- Глубже проверить админку, рассылки, создание/управление ботами, вебхуки и безопасность (batch 4).
- Повторить прогон после применения патча пользователем.
