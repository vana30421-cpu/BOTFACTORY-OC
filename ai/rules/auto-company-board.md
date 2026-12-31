# Правление (executive board, из auto-company) — правило BOTFACTORY-OC

Утверждено Founder 31.12.2026. Источник: https://github.com/nicepkg/auto-company.
Отряд «Правление» — 14 ролей-экспертов. Он не заменяет 25 департаментов и их роли: они остаются как есть.
Всего ролей: 262 роли департаментов + 14 ролей Правления = **276**.

## Где что лежит

| Что | Путь |
|---|---|
| 14 агентов-экспертов | `ai/board/agents/` |
| 35 скиллов (SKILL.md + references + scripts + templates) | `ai/board/skills/` |
| Рабочий цикл и правила сходимости | `ai/board/PROMPT.md` |
| Устав и безопасность | `ai/board/CHARTER.md` |
| Реестр отряда | `ai/board/roles.json`, `ai/board/README.md` |
| Память-эстафета | `ai/memory/consensus.md` |
| Скрипт цикла | `tools/auto_company_cycle.py` |
| Расписание 24/7 | `.github/workflows/auto-company-cycle.yml` (каждые 15 минут + ручной запуск) |
| Результаты циклов | `plans/auto-company/` |
| Лог циклов | `plans/auto-company-cycle.log` |

## 14 ролей (Правление, из auto-company)

| Слаг | Роль | Эксперт | Образ мышления |
|---|---|---|---|
| `ceo-bezos` | CEO | Джефф Безос | PR/FAQ, маховик, Day 1 |
| `cto-vogels` | CTO | Вернер Фогельс | проектирование под сбои, API first |
| `critic-munger` | Обратное мышление | Чарли Мангер | pre-mortem, ошибки мышления |
| `product-norman` | Продуктовый дизайн | Дон Норман | affordance, ментальные модели |
| `ui-duarte` | UI-дизайн | Матиас Дуарте | Material, типографика |
| `interaction-cooper` | Взаимодействие | Алан Купер | goal-directed design, персоны |
| `fullstack-dhh` | Фулстек | DHH | convention over configuration, монолит |
| `qa-bach` | QA | Джеймс Бах | исследовательское тестирование |
| `devops-hightower` | DevOps/SRE | Келси Хайтауэр | serverless, автоматизация всего |
| `marketing-godin` | Маркетинг | Сет Годин | фиолетовая корова, разрешающий маркетинг |
| `operations-pg` | Операции | Пол Грэм | do things that don't scale, рамен-прибыль |
| `sales-ross` | Продажи | Аарон Росс | предсказуемая выручка, воронка |
| `cfo-campbell` | CFO | Патрик Кэмпбелл | ценностное ценообразование, юнит-экономика |
| `research-thompson` | Исследования | Бен Томпсон | aggregation theory, цепочка ценности |

## 6 процессов

1. **Оценка нового продукта**: research-thompson → ceo-bezos → critic-munger → product-norman → cto-vogels → cfo-campbell
2. **Разработка функции**: interaction-cooper → ui-duarte → fullstack-dhh → qa-bach → devops-hightower
3. **Запуск продукта**: qa-bach → devops-hightower → marketing-godin → sales-ross → operations-pg → ceo-bezos
4. **Цены и монетизация**: research-thompson → cfo-campbell → sales-ross → critic-munger → ceo-bezos
5. **Недельный обзор**: operations-pg → sales-ross → cfo-campbell → qa-bach → ceo-bezos
6. **Поиск возможностей**: research-thompson → ceo-bezos → critic-munger → cfo-campbell

## Сходимость (обязательно)

1. **Круг 1** — брейншторм: каждая роль даёт по идее, в конце топ-3.
2. **Круг 2** — GO/NO-GO: critic-munger делает pre-mortem, research-thompson проверяет рынок, cfo-campbell считает деньги. Явный вердикт GO или NO-GO.
3. **Круг 3+** — только реальный результат: файл, правка, тест. Чистое обсуждение запрещено.
4. Один и тот же Next Action 2 раза подряд → сменить направление или сократить объём и выпустить.
5. 5 ошибок подряд → стоп и пометка в `ai/memory/consensus.md`; причина пишется всегда, молча не падать.
6. Лимит времени шага: `AC_STEP_TIMEOUT` (по умолчанию 420 с в Actions, 150 с локально).

## Цикл 24/7

- Каждые 15 минут GitHub Actions запускает `tools/auto_company_cycle.py --commit`.
- Скрипт читает `ai/memory/consensus.md`, `ai/memory/store.json`, `ai/board/PROMPT.md`.
- Берёт 1–3 задачи из kanopy «Сделать» по сроку и приоритету (kanopy_cli.py export, при недоступности — `kanopy-export.json`).
- Назначает роли Правления под задачу и департамент-исполнителя из существующих 25.
- Выполняет через бесплатные шлюзы `tools/free_llm.py` без ключей. Платные API запрещены.
- Пишет результат в `plans/auto-company/`, обновляет `consensus.md`, пишет строку в `plans/auto-company-cycle.log`, коммитит и пушит в main.
- Founder направляет цикл, меняя поле `## Next Action` в `consensus.md`.
- Ручной запуск: `python3 tools/auto_company_cycle.py --dry-run` (без сети), потом `--commit`; боевой — без `--dry-run`.

## Меню из 30 навыков-действий (доступные действия Правления)

Скиллы лежат в `ai/board/skills/` (35 штук). Ниже 30 действий, которые цикл и роли могут брать под задачу:

1. Глубокое исследование рынка — `deep-research`
2. Глубокий анализ и разбор — `deep-analysis`
3. Чтение и разбор материала — `deep-reading-analyst`
4. Научное критическое мышление — `scientific-critical-thinking`
5. Конкурентная разведка — `competitive-intelligence-analyst`
6. Размер рынка — `market-sizing-analysis`
7. Стратегия продукта — `product-strategist`
8. Бизнес-модели стартапа — `startup-business-models`
9. Финансовая модель — `startup-financial-modeling`
10. Юнит-экономика — `financial-unit-economics`
11. Ценообразование — `pricing-strategy`
12. Pre-mortem (риски до старта) — `premortem`
13. Запуск микро-SaaS — `micro-saas-launcher`
14. Стратегия контента — `content-strategy`
15. SEO-аудит — `seo-audit`
16. SEO-контент — `seo-content-strategist`
17. Email-цепочки — `email-sequence`
18. Холодные письма — `cold-email-sequence-generator`
19. Рост через сообщество — `community-led-growth`
20. Продвижение в Product Hunt — `ph-community-outreach`
21. Персоны пользователей — `user-persona-creation`
22. Синтез исследований — `user-research-synthesis`
23. Аудит UX — `ux-audit-rethink`
24. QA и тесты — `senior-qa`
25. Ревью безопасности кода — `code-review-security`
26. Аудит безопасности — `security-audit`
27. DevOps и инфраструктура — `devops`
28. Парсинг сайтов — `web-scraping`, `websh`
29. Работа с браузером — `agent-browser`
30. GitHub-разведка — `github-explorer`

Дополнительно: `find-skills`, `skill-creator`, `tailwind-v4-shadcn`, `team` (сборка команды под задачу).

## Безопасность (под правила BOTFACTORY-OC)

- Канал @BotFactoryCRnew не трогать никогда.
- Прод, прод-D1, секреты, платежи и деньги — только с явным «да» Founder.
- Балансы не выводить.
- Не удалять репозитории, Workers, D1 и данные пользователей.
- Никаких платных ключей и API: только бесплатные шлюзы.
- Секреты не попадают в репозиторий, логи и consensus.md.
