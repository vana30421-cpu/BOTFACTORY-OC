# Активная память компании (30.12.2026, приказ Founder)

Память — это ai/memory/store.json (факты и правила компании, в стиле mem0). Она обязательна к использованию, а не для галочки.

## Что обязана делать Buffy

1. Перед каждым запросом и перед каждым ответом: открыть память (ai/memory/store.json или `python tools/ai_memory.py brief`) и прочитать правила целиком: всё, что содержит «не трогать», «нельзя», «запрещено», «никогда», «только после», «обязан».
2. Перед задачей: `python tools/ai_memory.py search "<тема>"` — что уже пробовали, что решили, чего нельзя.
3. Если в памяти сказано «не трогать» или «делать вот так», делать именно так. Противоречие с текущим сообщением решает Founder.
4. Раз в 15 минут память обновляется: `python tools/ai_memory.py sync` (берёт новые строки из plans/self-improvement.md, ai/memory/lessons-learned.md, портфеля и перечня доверенных задач).
5. После каждой задачи факт или правило — строкой «- » в plans/self-improvement.md или ai/memory/lessons-learned.md, чтобы он попал в память.
6. Пароли, токены и личные данные в память не писать.

## Что делает GitHub Actions

- Workflow memory-guard-15min.yml каждые 15 минут: sync памяти, вывод правил (brief), проверка tools/memory_guard.py.
- memory_guard.py проверяет: память читается, в ней не меньше 50 фактов и не меньше 3 правил, память обновлялась за последние 60 минут, ни один инструмент не отписывает @BotFactoryCRnew, правила из памяти реально соблюдаются.
- Workflow ai-memory-15min.yml каждые 15 минут коммитит новые факты в ai/memory/store.json.
- Провал любого шага — красный workflow, правило считается нарушенным.

## Проекты, которые память должна знать всегда

- BOTFACTORY-OC: правила, 25 департаментов, 252 роли, GitHub Actions, оркестратор.
- botfactory: Creator (@BotFactory_Creator_Bot прод, @TestCreatorBotf_bot тест), тест https://creatorbot-test.vana30421.workers.dev, прод https://creatorbot.vana30421.workers.dev.
- kanopy (задачи), ITCRM, Sura, чаты проекта botfactory-cloud.

## Саморазвитие (добавлено 01.01.2027)
- Алгоритмы и память: ai/rules/self-evolution-algorithms.md.
- Каждый робот/агент перед работой читает ai/memory/store.json и ai/rules; после работы пишет короткую запись (что сделано, причина, правило) в plans/self-improvement.md или ai/memory/lessons-learned.md.
- Расписание: self-evolve каждые 5 мин, self-improve и memory sync каждые 15 мин.
