# Умный подбор заданий (day) — staging

Дата: 2026-12-18. База: `botfactory` main (batch 10 sync). Staging: `creatorbot-test`.

## Изменено

1. **Кнопка «🎯 Умный подбор» в меню «Заработок»** (`creatorbot_topup_fixed.js`)
   - Добавлена кнопка с callback `pr_earn_smart` рядом с «Задания + ₽».
2. **Обработчик `pr_earn_smart`**
   - Выбирает до 3 лучших доступных расширенных заданий по убыванию награды (исключая выполненные/ожидающие и собственные).
   - Показывает короткий список с прогнозом выплаты за 3 задания.
   - Кнопка «📋 Все задания» (`ext_tasks_list`) сохраняет доступ к полному списку.
   - Отдел: Заработок/UX. Приоритет: P2.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `7d65cf11-5d61-4dd2-935a-fb3b9ea2cd6f`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).
- Рабочие MGRAM/Trafsly/PiarFlow.
- Старый полный список заданий остаётся доступным по кнопке «Все задания».
