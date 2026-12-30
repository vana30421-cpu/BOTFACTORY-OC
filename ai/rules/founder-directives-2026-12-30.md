# Сверка приказов Founder за 30.12.2026 (обновлять каждый день)

Правило: каждый день Buffy проверяет, что всё, что Founder сказал за день, внедрено, сделано и работает. Нет доказательства — статус «не сделано» или «сделано, нужно проверить».

| Приказ | Где внедрено | Статус на 14:45 | Доказательство / что осталось |
|---|---|---|---|
| Ночные/дневные 15-мин циклы работают | будильники, workflows | работает частично | 5 циклов сегодня: gw-runner 34 задачи, оркестратор, подписки due=0 |
| Никогда не пушить старый код | ai/rules/never-old-code.md | работает | Docs check и live gate зелёные, тест 2026-12-30-1430 |
| Автономное развитие (3 уровня) | ai/rules/autonomous-development.md, портфель | работает | plans/autonomous-portfolio-2026-12-30.md |
| Корпоративная документация | ai/rules/corporate-documentation-system.md | внедрено | реестр документов, стандарт из 19 полей |
| Department Orchestrator | ai/rules/department-orchestrator.md, tools/department_orchestrator.py | работает | сегодня 25/25 департаментов, 68/252 ролей, пул задач исчерпан |
| GitHub Actions: доверенные операции | ai/rules/github-actions-operations.md | работает | predeploy-live-check success, security-audit success |
| Живые нажатия кнопок из Actions | tools/tg_live_check.py | НЕ работает | сессия Telegram в Actions отклонена, нажатия делает Buffy браузером |
| Контроль большинства департаментов | ai/rules/workforce-activity-control.md, workforce_activity_watch.py | работает, красный | 8/25 деп, 33/252 ролей на момент запуска; оркестратор расширен до 25/25 |
| ego-browser внедрён | ai/rules/ego-browser.md | внедрено как правило | Linux-облако не поддерживается, нужен Windows/macOS |
| ИИ-память (mem0 стиль) | ai/rules/ai-memory.md, tools/ai_memory.py, ai/memory/store.json | работает | 86 фактов, 5 правил, sync каждые 15 минут |
| Активная память перед каждым ответом | ai/rules/active-memory.md, memory-guard-15min.yml | внедрено | memory_guard.py зелёный |
| GitHub Actions ведут департаменты | ai/rules/github-actions-command.md | внедрено | расписание 15 минут описано |
| Creator: кнопки «Взять/Проверить» в /mini | коммит 2eb8665, деплой Buffy | сделано, живое нажатие не сделано | тест 2026-12-30-1430, db ok, /mini 200 |
| Creator: 4 нерабочие кнопки (напоминания, напомнить, ключи, вывод) | коммит e92a021, тест 2026-12-30-1500 | сделано, проверено кодом и API | /mini-api/earn/reminders 200, /remind, /integrations, /withdraw отвечают валидацией; 9 новых строк в /mini; живое нажатие в Telegram ещё не делал |
| Ключ Telegram-сессии для Actions | secrets TG_API_ID, TG_API_HASH, TG_SESSION_MAIN | НЕ работает | нужен вход в Telegram, решение Founder |
| Отчёты PDF 21:00, недельный, месячный | будильники | по расписанию | 21:00 сегодня |
