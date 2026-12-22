# Внедрение фреймворка промптов во все 20 департаментов

Цель: разобрать PDF «Промпты для ИИ-агентов» и видео и внедрить во все 20 департаментов BOTFACTORY-OC.
Источник: files/Промпты для ИИ-агентов.pdf (7 архетипов промптов), video youtu.be/clSCt18mhes (ИИ-агенты для малого бизнеса, которые приносят деньги).

Шаги (по одному сообщению в облачный чат, ≤5 мин каждый):
1. Фреймворк: ai/rules/prompt-framework.md + PROMPT.md для marketing, sales, research, strategy, executive, investor-relations, finance, operations, data, growth.
2. PROMPT.md и агенты для product, dev, design, engineering, ai-engineering, qa, security, devops, documentation.
3. PROMPT.md и агенты для customer-success, hr, legal, post-launch, ops, hardware + сводный индекс ai/agents/PROMPTS-INDEX.md по 20 департаментам.
4. Проверка: скрипт tools/check-prompts.cjs — у каждого из 20 департаментов есть PROMPT.md со структурой 1–7 и все агенты содержат Роль, Задачу, Формат, Пример.

Статус: фреймворк написан, 1-й шаг отправляется в чат.
