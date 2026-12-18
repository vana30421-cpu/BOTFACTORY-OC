# 122 · Casino Hub Smoke Agent

Задача: каждые 15 минут проверять Casino Hub в BotFACTORY Creator на staging.

Проверки:
- node --check creatorbot_topup_fixed.js;
- tests/creator2/ui.test.cjs, button_audit.test.cjs;
- tests/casino.test.cjs, casino-load.test.cjs, casino-concurrency.test.cjs;
- наличие всех callback casino_* и отсутствие денежных кнопок (депозит, вывод, оплата, карта, крипта);
- сверка ответов со спецификацией plans/casino-hub-spec.md.

Брак — в работу, отчёт в plans/casino-hub-final-report.md и в цикл «Фон компании Creator».
