# T-006 — Казино #28: DuckyDice 1:1, батч 1

- Владелец: Егор. Поставлено: 23.12.2026 22:22 МСК. Срок: 24.12.2026 20:00 МСК.
- Статус: DONE (код + тесты + push в main botfactory). Staging deploy и live QA — Buffy.

## Объём
Меню, 500 фриспинов, Играть, Получить очки, Профиль, Рефералы, Владельцам чатов (+язык 12 шт.), История игр/транзакций, Чеки (рабочие, лимит 20), Перевод, Ежедневный розыгрыш 5000+3000, Вывод. Бонусы/настройки из 58639fe не тронуты. Виртуальные очки, без платежей.

## Файлы
- creatorbot_topup_fixed.js (handleCasinoBot)
- tests/casino.test.cjs, tests/casino-main-screen-callbacks.test.cjs
- wrangler.staging.toml (VERSION 2026-12-23-2245)
- TASKS.md

## Проверки
node --check PASS; casino.test 31/31; casino-main-screen-callbacks PASS; casino-start-worker PASS; casino-callback-worker PASS; ui.test 185/0; screens.test 26/0; button_audit 16 pre-existing.

## Осталось
Игры и их экраны — следующий батч от Егора. Staging deploy и живые нажатия — Buffy.
