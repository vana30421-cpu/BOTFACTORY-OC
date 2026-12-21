# Отчёт департамента security

- Время (МСК): 2026-12-21 15:46
- Ролей в департаменте: 5
- Задач в очереди: 0
- Проверено файлов: 106
- Проверено строк: 72187
- Найдено: 19
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Security: 106 файлов, 72187 строк, находок 19.

## Находки (файл:строка)
- Секреты: 0 совпадений в 106 файлах
- tests/vip-hosting-admin.test.cjs:445: похоже на токен Telegram — const token = "123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghi
- creatorbot_topup_fixed.js:11627: баланс или сумма в логе — console.log(`[TOGGLE-PRE] 💳 Автопокупка ${monthlyPrice}₽: hostBal=${bot.hostingBalance}, u
- creatorbot_topup_fixed.js:11643: баланс или сумма в логе — console.log(`[TOGGLE-PRE] 🟢 Включаем бота #${gId}: hostBal=${bot.hostingBalance}`);
- creatorbot_topup_fixed.js:59092: баланс или сумма в логе — console.log(`[RETRO_FREEZE] Бот ${botId}: добавлено ${freezeToAdd} в заморозку, баланс ${b
- creatorbot_topup_fixed.js:59219: баланс или сумма в логе — console.log(`[RETRO_PENALTY] Штраф: юзер ${userId}, канал ${sub.channel_id}, сожжено froze
- creatorbot_topup_fixed.js:59259: баланс или сумма в логе — console.log(`[RETRO_ENRICH] Штраф: юзер ${sub.user_id}, канал ${sub.channel_id}, сожжено f
- creatorbot_topup_fixed.js:59276: баланс или сумма в логе — console.log(`[CREATORY] Разморожено: юзер ${userId}, сумма ${p.amount}`);
- creatorbot_topup_fixed.js:59320: баланс или сумма в логе — console.log(`[CREATORY] Штраф: юзер ${userId}, канал ${sub.channel_id}, сожжено frozen=${e
- creatorbot_topup_fixed.js:60090: баланс или сумма в логе — console.log(`[CRON_UNFREEZE] Разморожено: юзер ${p.user_id}, бот ${p.bot_id}, сумма ${p.am
- creatorbot_topup_fixed.js:6564: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo
- creatorbot_topup_fixed.js:7908: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo
- tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.
- tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE
- Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10)
- HTTP-эндпоинты: 0

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. Секреты: 0 совпадений в 106 файлах; tests/vip-hosting-admin.test.cjs:445: похоже на токен Telegram — const token = "123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghi; creatorbot_topup_fixed.js:11627: баланс или сумма в логе — console.log(`[TOGGLE-PRE] 💳 Автопокупка ${monthlyPrice}₽: hostBal=${bot.hostingBalance}, u; creatorbot_topup_fixed.js:11643: баланс или сумма в логе — console.log(`[TOGGLE-PRE] 🟢 Включаем бота #${gId}: hostBal=${bot.hostingBalance}`);; creatorbot_topup_fixed.js:59092: баланс или сумма в логе — console.log(`[RETRO_FREEZE] Бот ${botId}: добавлено ${freezeToAdd} в заморозку, баланс ${b; creatorbot_topup_fixed.js:59219: баланс или сумма в логе — console.log(`[RETRO_PENALTY] Штраф: юзер ${userId}, канал ${sub.channel_id}, сожжено froze; creatorbot_topup_fixed.js:59259: баланс или сумма в логе — console.log(`[RETRO_ENRICH] Штраф: юзер ${sub.user_id}, канал ${sub.channel_id}, сожжено f; creatorbot_topup_fixed.js:59276: баланс или сумма в логе — console.log(`[CREATORY] Разморожено: юзер ${userId}, сумма ${p.amount}`);; creatorbot_topup_fixed.js:59320: баланс или сумма в логе — console.log(`[CREATORY] Штраф: юзер ${userId}, канал ${sub.channel_id}, сожжено frozen=${e; creatorbot_topup_fixed.js:60090: баланс или сумма в логе — console.log(`[CRON_UNFREEZE] Разморожено: юзер ${p.user_id}, бот ${p.bot_id}, сумма ${p.am; creatorbot_topup_fixed.js:6564: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo; creatorbot_topup_fixed.js:7908: webhookSecret off — return new Response(JSON.stringify({ ok: true, worker: "creatorbot-test", webhoo; tests/webhook-secret.test.cjs:61: webhookSecret off — // /health exposes webhookSecret as on/off.; tests/webhook-secret.test.cjs:62: webhookSecret off — assert.match(source, /webhookSecret: \(env\.WEBHOOK_SECRET \|\| env\.TELEGRAM_WE; Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10); HTTP-эндпоинты: 0
