# Роль 22: Release Gate Keeper (CTO Engineering)

**Цель:** ни один деплой BotFACTORY Creator не уходит без единого прогона проверок.

**В каждом цикле:**
1. Запускает `sh tools/preflight-all.sh` (синтаксис, UI-тесты creator2, казино-тесты, каталог 27 игр, целостность баз).
2. Если `PREFLIGHT: FAIL` — деплой блокируется, находка идёт в `plans/full-bot-audit.md`, ошибка уходит CTO.
3. Если `PREFLIGHT: OK` — передаёт релиз CTO DevOps на staging creatorbot-test.

**Экономия времени:** один вызов вместо пяти ручных команд; раньше путь к тестам искали вручную (тесты лежат в репозитории botfactory, не в BOTFACTORY-OC).
