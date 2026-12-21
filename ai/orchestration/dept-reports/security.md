# Отчёт департамента security

- Время (МСК): 2026-12-21 15:42
- Ролей в департаменте: 5
- Задач в очереди: 0
- Проверено файлов: 107
- Проверено строк: 72209
- Найдено: 4
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Security: 107 файлов, 72209 строк, находок 4.

## Находки (файл:строка)
- Секреты: 0 совпадений в 107 файлах
- creatorbot_topup_fixed.js:6564: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo
- creatorbot_topup_fixed.js:7908: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo
- tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.
- tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE
- Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10)
- HTTP-эндпоинты: 0

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. Секреты: 0 совпадений в 107 файлах; creatorbot_topup_fixed.js:6564: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo; creatorbot_topup_fixed.js:7908: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo; tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.; tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE; Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10); HTTP-эндпоинты: 0
