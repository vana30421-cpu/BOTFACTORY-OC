# Ночной аудит Creator — Batch 8

Дата: 2026-12-18. База: `botfactory` main (batch 7 sync). Staging: `creatorbot-test`.

## Исправлено (4)

1. **История выводов: защита от undefined date** (`creatorbot_topup_fixed.js` ~2734)
   - Запись без даты могла блокировать подсчёт суточного лимита.
   - Добавлена проверка `!t.date`.
   - Отдел: платежи/вывод. Приоритет: P2.

2. **YooMoney webhook: withdraw_amount = 0 теперь учитывается** (~4072)
   - `data.withdraw_amount || data.amount` пропускал ноль.
   - Заменено на проверку `!= null`.
   - Отдел: платежи/вебхуки. Приоритет: P3.

3. **Создание бота: очистка временных полей** (~20567)
   - `temp_template`, `tempCustomType`, `tempCustomTitle` не удалялись.
   - Добавлено удаление.
   - Отдел: создание ботов. Приоритет: P3.

4. **Промокоды: защита от NaN/повреждённого amount** (~36054)
   - Чек с невалидной суммой мог давать NaN на баланс.
   - Добавлена проверка и сообщение об ошибке.
   - Отдел: промокоды/платежи. Приоритет: P2.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `dfe3fde0-f25c-427c-9858-e83b636749a9`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).

## Осталось

- Финальный прогон и сводка batches 1–8.
