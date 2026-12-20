# Отчёт департамента ai-engineering

- Время (МСК): 2026-12-20 18:30
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 210
- Проверено строк: 8705
- Найдено: 194
- Изменено файлов: 1

## Итог цикла
AI-engineering: проверено 210 файлов, находок 194.

## Находки (файл:строка)
- oc-repo/scripts/dept_runner.py:201: зашитая модель — if "gpt-4o-mini" in line or "gpt-4" in line:
- Слабые промпты (<80 строк): 193 — ai/agents/agent-template.md, ai/agents/PROMPTS-INDEX.md, ai/agents/investor-relations/cap-table-agent.md, ai/agents/investor-relations/PROMPT.md, ai/agents/investor-relations/board-governance-agent.md

## Задачи в работу
- Дописать слабые промпты — 193 файлов короче 80 строк — готово, когда: все промпты >= 80 строк

## Автоисправление
- исправление: oc-repo/scripts/dept_runner.py:201: зашитая модель — if "gpt-4o-mini" in line or "gpt-4" i (ai/orchestration/dept-fixes/ai-engineering.md)

## Находка
oc-repo/scripts/dept_runner.py:201: зашитая модель — if "gpt-4o-mini" in line or "gpt-4" in line:; Слабые промпты (<80 строк): 193 — ai/agents/agent-template.md, ai/agents/PROMPTS-INDEX.md, ai/agents/investor-relations/cap-table-agent.md, ai/agents/investor-relations/PROMPT.md, ai/agents/investor-relations/board-governance-agent.md
