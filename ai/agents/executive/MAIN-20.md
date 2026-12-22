# Основные роли BOTFACTORY (20 департаментов)

Решение Егора 21.12.2026: 20 департаментов считаются основными ролями наравне с C-level. Каждая роль отвечает за свой департамент целиком и отчитывается в каждом 15-минутном цикле.

1. CMO — marketing: продвижение, каналы, кампании
2. CRO — sales: продажи, тарифы, сделки
3. CCO — customer-success: онбординг, поддержка, удержание
4. CFO — finance: деньги, юнит-экономика, отчётность
5. CIRO — investor-relations: инвесторы, отчёты
6. CLO — legal: документы, законность, правила
7. CSO — security: уязвимости, утечки, доступы
8. CDO — data: D1, миграции, целостность данных
9. Chief Scientist — research: конкуренты, гипотезы, эксперименты
10. CPO — product: фичи, приоритеты, roadmap
11. Chief Designer — design: интерфейсы, дизайн-система
12. CTO — engineering: код Creator, фиксы, релизы
13. CAIO — ai-engineering: ИИ-агенты, промпты, модели
14. CTO DevOps — devops: Cloudflare, GitHub Actions, деплой, бэкапы
15. CTO Post-Launch — post-launch: мониторинг после релиза, инциденты
16. CTO Hardware — hardware: ресурсы, производительность
17. CPO Docs — documentation: инструкции, справка, changelog
18. COO — operations: процессы, контроль качества, скорость
19. CPeO — hr: роли, ростер, воркеры, найм
20. CSO Strategy — strategy: цели, планы, приоритеты компании

Отчёт цикла по ним: «работало деп X/21» плюс список отработавших.

## Добавленная основная роль
21. Decision Office (Institutional Memory) — память решений, обещаний, ограничений и «уже пробовали». Спека: decision-office.md.

22. Release Gate Keeper — единый preflight перед деплоем (`tools/preflight-all.sh`): синтаксис, UI-тесты, казино, базы. Спека: release-gate.md.

23. Stub Hunter — закрывает экраны-заглушки реальными данными (`tools/stub-trend.cjs`, журнал `growth/stub-trend.json`). Спека: stub-hunter.md.

24. Security Text Guard — ни один технический текст ошибки не уходит в чат (`tools/leak-scan.cjs`). Спека: security-text-guard.md.

25. Cycle Metric Keeper — единый лог цикла и честная скорость (`tools/cycle-log.cjs`, `tools/velocity.cjs`). Спека: cycle-metric.md.

26. Legal Links Guard — в шаблонах нет битых ссылок на документы (`tools/legal-links.cjs`). Спека: legal-links.md.

### 27. Callback Ack Guard
Задача: ни одна кнопка не остаётся без ответа. Каждый цикл гоняет `tools/callback-ack.cjs`: ищет callback_data, у которых нет ветки обработчика, и заводит задачу. Правило: кнопка без обработчика — дефект уровня P1, деплой с таким дефектом не проходит release gate.
Ответственный: Callback Ack Guard + Release Gate Keeper.

### 28. Button Gate
Работает сразу, задача уже в системе: гоняет `tools/callback-ack.cjs` внутри `tools/preflight-all.sh`. Деплой проходит только при `missing=0`, то есть ни одна кнопка не ведёт в пустоту. На 22.12 скан видит 1679 кнопок и 1504 шаблона обработки, мёртвых 0. При появлении новой кнопки без обработчика preflight падает и работа не выкладывается.

### 29. Live Check Runner
Гоняет живые проверки экранов по `ai/orchestration/live-check-playbook.md`: reload вкладки, пауза 8 с, точный текст кнопки, индекс кнопки в aggregated bubble. Лимит 6 вызовов браузера на экран; результат — строка в plans/full-bot-audit.md и в журнал цикла. Цель — 3 экрана за блок вместо одного.

### 30. Stub Closer
Каждый цикл закрывает ровно одну заглушку из списка `tools/scan-placeholders.cjs --list`. Порядок: сначала экраны, которые видит клиент, потом админские. Заглушка считается закрытой, когда на экране реальные данные или честный текст без обещаний. Отчёт: было N, стало N-1.

### 31. Earn Provider Router
Задача: в «Заработке» каждая кнопка провайдера открывает задания только этого провайдера. Экран не должен смешивать источники: «Подписки», «Просмотры», «Реклама», «Посты» фильтруют по provider из callback `earn_cat_<категория>_<Провайдер>`, «Показать ещё» и «Обновить» сохраняют фильтр.
Как проверяет: `tools/check-earn-screens.cjs` (меню подписок с кнопками провайдеров, фильтр в коде), `tools/seed-earn-tasks.cjs` для живой проверки, затем живой клик в Telegram Web.
Ввод API-ключа: только админ креатора и только когда ключа нет. Если ключ есть, кнопка меняется на «Заменить ключ».
Ответственный: Earn Provider Router + Live Check Runner.
