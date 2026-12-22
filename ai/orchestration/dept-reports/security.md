# Отчёт департамента security

- Время (МСК): 2026-12-22 13:49
- Ролей в департаменте: 5
- Задач в очереди: 0
- Проверено файлов: 109
- Проверено строк: 73861
- Найдено: 7
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Security: 109 файлов, 73861 строк, находок 7.

## Находки (файл:строка)
- Секреты: 0 совпадений в 109 файлах
- Токенов Telegram в коде: 0
- tests/vip-hosting-admin.test.cjs:595: баланс или сумма в логе — console.log("PASS: hosting purchase atomic debit, duplicate, insufficient balance and owne
- tests/cryptobot-manual-check.test.cjs:55: баланс или сумма в логе — console.log("CryptoBot manual invoice-check scenarios:", cases.length + "/15 passed; owner
- tests/payment-method-emojis.test.cjs:51: баланс или сумма в логе — console.log("Payment method emoji and provider invoice amount display contracts passed.");
- creatorbot_topup_fixed.js:6716: webhookSecret off — return new Response(JSON.stringify({ ok: _dbOk, worker: "creatorbot-test", webho
- creatorbot_topup_fixed.js:8060: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo
- tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.
- tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE
- Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10)
- HTTP-эндпоинты: 0

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. Секреты: 0 совпадений в 109 файлах; Токенов Telegram в коде: 0; tests/vip-hosting-admin.test.cjs:595: баланс или сумма в логе — console.log("PASS: hosting purchase atomic debit, duplicate, insufficient balance and owne; tests/cryptobot-manual-check.test.cjs:55: баланс или сумма в логе — console.log("CryptoBot manual invoice-check scenarios:", cases.length + "/15 passed; owner; tests/payment-method-emojis.test.cjs:51: баланс или сумма в логе — console.log("Payment method emoji and provider invoice amount display contracts passed.");; creatorbot_topup_fixed.js:6716: webhookSecret off — return new Response(JSON.stringify({ ok: _dbOk, worker: "creatorbot-test", webho; creatorbot_topup_fixed.js:8060: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo; tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.; tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE; Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10); HTTP-эндпоинты: 0
