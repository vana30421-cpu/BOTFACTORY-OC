# Отчёт департамента ai-engineering

- Время (МСК): 2026-12-20 20:45
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 204
- Проверено строк: 8747
- Найдено: 197
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
AI-engineering: проверено 204 файлов, находок 197.

## Находки (файл:строка)
- scripts/dept_runner.py:239: зашитая модель — if "gpt-4o-mini" in line or "gpt-4" in line:
- runtime/companyos/providers/openai.py:21: зашитая модель — default_model = "gpt-4o-mini"
- runtime/tests/test_providers.py:122: зашитая модель — "model": "gpt-4o-mini",
- runtime/tests/test_config.py:100: зашитая модель — "provider": {"name": "openai", "model": "gpt-4o-mini"},
- Слабые промпты (<80 строк): 193 — ai/agents/agent-template.md, ai/agents/PROMPTS-INDEX.md, ai/agents/documentation/README.md, ai/agents/documentation/technical-writer-agent.md, ai/agents/documentation/PROMPT.md
- ai/agents/ai-engineering/llm-engineer-agent.md: добавлено правило честного отчёта

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. scripts/dept_runner.py:239: зашитая модель — if "gpt-4o-mini" in line or "gpt-4" in line:; runtime/companyos/providers/openai.py:21: зашитая модель — default_model = "gpt-4o-mini"; runtime/tests/test_providers.py:122: зашитая модель — "model": "gpt-4o-mini",; runtime/tests/test_config.py:100: зашитая модель — "provider": {"name": "openai", "model": "gpt-4o-mini"},; Слабые промпты (<80 строк): 193 — ai/agents/agent-template.md, ai/agents/PROMPTS-INDEX.md, ai/agents/documentation/README.md, ai/agents/documentation/technical-writer-agent.md, ai/agents/documentation/PROMPT.md; ai/agents/ai-engineering/llm-engineer-agent.md: добавлено правило честного отчёта
