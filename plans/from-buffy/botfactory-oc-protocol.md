# BOTFACTORY-OC: обязательный порядок работы над BotFACTORY

Источник: vana30421-cpu/BOTFACTORY-OC (CompanyOS v3.0).
Выжимка из handbook/governance/request-execution-standard.md, ai/orchestration/mars-workbench.md, ai/memory/README.md.

## Главное правило
ЛЮБАЯ задача по BotFACTORY (вопрос, аудит, план, код, фикс, деплой, отчёт) идёт по одному жизненному циклу запроса. Ни один шаг не пропускать.

## Жизненный цикл запроса (10 шагов)
1. Область: точный репозиторий, ветка, окружение, тип запроса.
2. Свежесть: fetch target branch, HEAD, ветка, свежие коммиты, PR, CI, деплой, инвентарь. GitHub — источник истины.
3. Входная точка: прочитать AGENTS.md и TASKS.md, затем обязательные политики целиком.
4. Память: project-registry, project memory, активная задача/чекпоинт, решения, уроки, риски. Проверять дату/коммит.
5. Трассировка: весь путь исполнения запроса плюс тесты, конфиги, миграции.
6. План и действие: цель, объём, критерии, риск, зависимости, проверка. Безопасные шаги выполнять без лишних вопросов.
7. Независимая проверка: diff и пропорциональные проверки, каждую отметить PASS/FAIL/NOT RUN/BLOCKED с доказательством. План, коммит, CI, деплой, E2E — разные состояния.
8. Сохранение до ответа: TASKS.md, request ledger, память/решения/уроки.
9. Улучшение системы: один урок или «no process change».
10. Закрытие: перечитать изменённые файлы, проверить коммит/PR, отчитаться только о наблюдаемом.

## Канонические хранилища
- Реестр проектов: BOTFACTORY-OC ai/memory/project-registry.json
- Состояние: TASKS.md в репозитории BotFACTORY
- Request ledger: memory/request-ledger.jsonl
- Память проекта, решения, уроки, метрики (lead time, first-pass success, rework, escaped defects, покрытие)

## Request ledger (одно событие на запрос)
Поля: event_id; occurred_at (UTC); project_id, repository, branch, head_before; request_summary, request_type; task_id; context_sources; actions; verification (проверка + PASS/FAIL/NOT_RUN/BLOCKED + доказательство); memory_updates; lesson или no change; status DONE/PARTIAL/BLOCKED/NO_CHANGE. Без секретов, токенов, ключей, платёжных данных и полных транскриптов.

## Состояние задачи
Обновлять TASKS.md: ID, цель, владелец, объём, non-goals, критерии готовности, риск, план, статус, дата. После шага чекпоинт: ветка, commit SHA, файлы, тесты, блокеры, следующее действие. DONE только после критериев, ревью diff, проверок и перечитывания.

## MARS-мастерская
Проверить идентичность проекта; мастерскую (дерево, карта entrypoint, команды, зависимости, миграции, CI, стандарты, runbooks); инструменты и доступы; роли (оркестратор, планировщик, исполнитель, ревьюер, QA, security, Goal Keeper); страховку (known-good коммит, ветка, бэкапы); правила (запреты, граница прода, гейты согласования, секреты, definition of done). Нет важного — BLOCKER.

## Конвейер
REQUESTED → PROJECT_RESOLVED → REPOSITORY_REFRESHED → CONTEXT_LOADED → TASK_SPECIFIED → PLAN_APPROVED_BY_POLICY → EXECUTING → TESTING → INDEPENDENT_REVIEW → PERSISTING → RETROSPECTIVE → DONE | PARTIAL | BLOCKED | FAILED.
Переход только при выполненном гейте; каждый переход — трассировка с request id, project id, веткой, доказательством.

## Правила Егора поверх BOTFACTORY-OC
- Скорость: действовать сразу, минимум лишних чтений и пауз, не зависать.
- Уточнять только важное и опасное (деньги, удаление, отправка от его имени, прод).
- Отчёт короткий, по-русски, с заголовками и списками.
- Прод creatorbot не трогать, стенд creatorbot-test.
