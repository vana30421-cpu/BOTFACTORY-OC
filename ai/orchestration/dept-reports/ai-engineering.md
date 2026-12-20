# Отчёт департамента ai-engineering

- Время (МСК): 2026-12-20 19:45
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 204
- Проверено строк: 8695
- Найдено: 197
- Изменено файлов: 0
- Модель: no-model

## Итог цикла
AI-engineering: проверено 204 файлов, находок 197.

## Находки (файл:строка)
- runtime/tests/test_config.py:100: зашитая модель — "provider": {"name": "openai", "model": "gpt-4o-mini"},
- runtime/tests/test_providers.py:122: зашитая модель — "model": "gpt-4o-mini",
- runtime/companyos/providers/openai.py:21: зашитая модель — default_model = "gpt-4o-mini"
- scripts/dept_runner.py:238: зашитая модель — if "gpt-4o-mini" in line or "gpt-4" in line:
- Слабые промпты (<80 строк): 193 — ai/agents/PROMPTS-INDEX.md, ai/agents/agent-template.md, ai/agents/marketing/README.md, ai/agents/marketing/PROMPT.md, ai/agents/marketing/brand-communications-agent.md

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. runtime/tests/test_config.py:100: зашитая модель — "provider": {"name": "openai", "model": "gpt-4o-mini"},; runtime/tests/test_providers.py:122: зашитая модель — "model": "gpt-4o-mini",; runtime/companyos/providers/openai.py:21: зашитая модель — default_model = "gpt-4o-mini"; scripts/dept_runner.py:238: зашитая модель — if "gpt-4o-mini" in line or "gpt-4" in line:; Слабые промпты (<80 строк): 193 — ai/agents/PROMPTS-INDEX.md, ai/agents/agent-template.md, ai/agents/marketing/README.md, ai/agents/marketing/PROMPT.md, ai/agents/marketing/brand-communications-agent.md
