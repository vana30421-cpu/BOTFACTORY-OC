# Шаблон Казино-бота (day) — staging

Дата: 2026-12-18. База: staging creatorbot-test (adapters). Staging: creatorbot-test.

## Изменено

1. **Шаблон «Казино» включён для выбора** (order_bot → tpl_select_casino): убрана заглушка «в разработке», бот доступен для создания по выбору.
2. **`handleCasinoBot` реализован** (Telegram Bot API):
   - Меню игр: кубик (dice), crash, слоты; ставки через inline-кнопки.
   - Баланс игрока, история игр (последние 20).
   - Результаты и выплаты по коэффициентам (CASINO_DICE_COEFF, CASINO_CRASH_COEFF, CASINO_SLOTS_COEFF), лимиты ставок (CASINO_MIN_BET, CASINO_MAX_BET).
   - Пополнение/вывод — через обращение к админу.
   - Админ-панель: статистика, логи, выдача/списание баланса, лимиты и коэффициенты через команды (/addbalance, /subbalance, /setminbet, /setmaxbet, /setdice, /setcrash, /setslots).
   - Данные игроков в таблице `casino_players` (bot_token, user_id).
3. Хранение конфига в managed bot config; остальные типы ботов и интеграции не затронуты.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `86519c67-e08e-4a70-a7c9-d67e4d2f0190`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- Рабочие MGRAM/Trafsly/PiarFlow и остальные шаблоны.
