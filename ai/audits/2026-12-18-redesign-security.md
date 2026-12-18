# Глобальный патч безопасности №2 (редизайн, этап 2)

Дата: 2026-12-18. Staging: creatorbot-test, Version ID 27515661-a6ff-433d-8291-d1a6b8e56487.

## Изменения

- Глобальный security-gate в fetch: валидация callback_data (≤64 байт, безопасный набор символов).
- Ранняя проверка админ-префиксов по списку админов.
- Общий rate-limit (300 мс на ключ пользователя+действие).
- Опциональная проверка X-Telegram-Bot-Api-Secret-Token при наличии WEBHOOK_SECRET/TELEGRAM_WEBHOOK_SECRET.
- Каркас идемпотентности платежей и изоляции дочерних ботов (документировано; детальная доработка — следующие этапы).

## Проверки

- node --check: PASS
- tests/creator2/ui.test.cjs: 91 pass / 0 fail
- tests/mgram-partner-sync.test.cjs: PASS
- Smoke GET /: 200 Worker Alive
