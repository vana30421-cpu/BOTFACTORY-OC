# Правило: найм и развитие ИИ каждый цикл (22.12.2026, Егор)
Каждый 15-минутный цикл `dept-parallel-cycle` перед ролями запускает `scripts/ai_hr_cycle.py`:
- ai-engineering нанимает нового ИИ-работника (файл роли в ai/agents/ai-engineering), сразу ставит его в работу (role-work) и улучшает одного из старых работников.
- customer-success делает то же в своей сфере и обновляет постоянный анализ клиентов (dept-reports/customer-success-analysis.md).
- data каждый цикл обновляет сводку данных для всех департаментов (ai/orchestration/data-digest.md).
Найм и улучшения пишутся в ai/memory/growth/<дата>.md и workers-roster.md.
