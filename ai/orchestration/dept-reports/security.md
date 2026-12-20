# Отчёт департамента security

- Время (МСК): 2026-12-20 20:16
- Ролей в департаменте: 5
- Задач в очереди: 0
- Проверено файлов: 104
- Проверено строк: 439506
- Найдено: 4
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Security: 104 файлов, 439506 строк, находок 4.

## Находки (файл:строка)
- Секреты: 0 совпадений в 104 файлах
- creatorbot_topup_fixed.js:6464: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo
- creatorbot_topup_fixed.js:7804: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo
- tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.
- tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE
- Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10)
- HTTP-эндпоинты: 0

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. Секреты: 0 совпадений в 104 файлах; creatorbot_topup_fixed.js:6464: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo; creatorbot_topup_fixed.js:7804: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo; tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.; tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE; Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10); HTTP-эндпоинты: 0
