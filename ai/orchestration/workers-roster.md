# Ростер воркеров в работе

Правило Егора (18.12.2026): все 109+ ролей работают в каждом 15-минутном цикле; постоянный контроль качества, тестов и скорости от CEO. В конце каждого анализа — строка «сейчас: скорость X задач / час» и «рабочих Y шт.».

## Порядок 28.12.2026 (решение фаундера)

Активны только роли с измеримым результатом. Машиночитаемый список: `ai/orchestration/active-roles.json`.

| Статус | Роли | Что даёт |
|---|---|---|
| Активна | devops/button-smoke-agent | smoke кнопок Creator, лог нажатий |
| Активна | qa/casino-smoke-agent, post-launch/casino-live-check-agent | проверка казино #28 нажатиями |
| Активна | qa/full-suite-agent | полный регресс тестов Creator |
| Активна | qa/callback-live-checker-agent, devops/telegram-callback-doctor-agent | ни одно нажатие без ответа |
| Активна | qa/screen-live-verifier-agent, qa/earn-screens-qa-agent, qa/web-login-qa-agent | живые экраны и веб-вход |
| Активна | qa/health-verifier-agent, qa/selfcheck-watcher-agent | staging health и selfcheck |
| Активна | devops/release-gate-agent, devops/site-reliability-agent, devops/webhook-delivery-auditor-agent, engineering/release-deploy-agent | деплой-проверка и вебхуки |
| Активна | post-launch/bug-triage-agent, post-launch/regression-agent | разбор ошибок прода и регресс |
| Активна | operations/project-management-agent, executive/decision-office | задачи kanopy по приоритету фаундера, журнал решений |
| По запросу | все остальные роли из ai/agents/ | спецификации сохранены, запуск по задаче из kanopy |

### Дубли сведены (одна роль — один владелец)
- `ai/agents/dev/*` (backup-verifier-agent, deploy-runner-agent) → департамент `engineering`, владелец `engineering/release-deploy-agent.md`. Статус: по запросу. Спецификации сохранены.
- `ai/agents/ops/*` (cost-watch-agent, growth-analyst-agent) → департамент `devops`, владелец `devops/site-reliability-agent.md`. Статус: по запросу. Спецификации сохранены.
- Новые роли не нанимаются без записи в `ai/memory/decisions/` и согласия фаундера.

## Как работает
- Каждый цикл — задание каждой роли: что проверить, что улучшить, какой артефакт сделать.
- Результат каждой роли — конкретный вклад в BOTFACTORY-OC в тот же цикл.
- Контроль CEO каждый цикл: качество, тесты, скорость, реальные нажатия в тест-креаторе. Брак в работу.
- ОБЯЗАТЕЛЬНО перед деплоем и после: проверка реальными нажатиями в @TestCreatorBotf_bot. Не работает — искать ошибку, пока цель не решена.
- Минимум 6 закрытых задач за цикл (6 × 4 = 24/час).
- Новая роль сразу в ростер и в работу.

## В работе сейчас (18.12, 14:57)
| Роль | Файл | Задача |
|---|---|---|
| Self-Improvement Agent | ai/agents/operations/self-improvement-agent.md | разбор задержек цикла и улучшение процесса |
| Speed Agent | ai/agents/devops/speed-agent.md | скорость 22+ задачи/час: замер, поиск тормозов, одно ускорение в час |
| Все роли 20 департаментов и старший состав | ai/agents/ | чек-лист своего участка: одна находка, один вклад |
| CEO | ai/agents/executive/ | контроль качества, тестов и скорости каждый цикл |

## Состав (18.12, 14:57)
- Старший состав (executive): 14
- Департаменты (20): 96
- Всего: 110

## Рост 21:00 (18.12)
- +Button Smoke Agent (devops): ai/agents/devops/button-smoke-agent.md — живой smoke staging каждые 15 мин.
- Всего: 117.

## Правило 21:10 (18.12)
- Все 20 департаментов в облаке каждый 15-минутный цикл; маркетинг и остальные не простаивают.
- Планка скорости ×1.5: 36 задач/час (9 за 15 минут).

## Рост 22:00 (18.12)
- +Webhook Integrations Agent (engineering): ai/agents/engineering/webhook-integrations-agent.md — вебхуки отписок и Boostly.
- Всего: 118.

## Рост 23:00 (18.12)
- +Menu Entry Guardian Agent (design): ai/agents/design/menu-entry-guardian-agent.md — все входы открывают новый дизайн.
- Всего: 119.

## Рост 08:00 (19.12)
- +Telegram Tasks Agent (operations): ai/agents/operations/telegram-tasks-agent.md — задания и отписки Telegram-ботов, фиксация блокеров.
- +автоматизация staging-health-15min.yml — проверка /, /mini, /app и /mini-api/me каждые 15 минут.
- Всего: 125.

## Рост 10:00 (19.12)
- +Full Suite Agent (qa): ai/agents/qa/full-suite-agent.md — полный регресс всех тестов Creator.
- +автоматизация full-suite-30min.yml — полный набор тестов каждые 30 минут.
- Всего: 126.

## Рост 15:00 (19.12)
- +Ad Window Watchdog Agent (operations): ai/agents/operations/ad-window-watchdog-agent.md — проверка окна рекламы до кликов, не более 1 попытки за цикл при «окно устарело».
- +автоматизация tools/cycle-fast-check.cjs — HTTP-проверка staging (/, /mini, /app, /widget/28.png) за один запуск.
- Всего: 127.

## Рост 16:00 (19.12)
- +Data Restore Agent (devops): ai/agents/devops/data-restore-agent.md — проверка отката D1 из бэкапа на копии.
- +автоматизация .github/workflows/speed-plus-10-15min.yml — проверка скорости +10%/час каждые 15 минут с записью истории.
- Всего: 128.

## Рост 17:00 (19.12)
- +Widget Watermark QA (design): ai/agents/design/widget-watermark-qa-agent.md — проверка, что водяные знаки BOTFACTORY и FORNAVE есть на виджете и читаются на фоне.
- +автоматизация tools/widget-wm-check.cjs — скачивает /widget/28.png со staging и проверяет размер и наличие полосы водяных знаков.
- Всего: 129.

## Рост 18:00 (19.12)
- +Invoice Expiry Watchdog (finance): ai/agents/finance/invoice-expiry-watchdog-agent.md — следит, что каждый неоплаченный счёт через 60 минут даёт админу сообщение с номером, и что номер есть во всех потоках.
- +автоматизация tools/invoice-flows-check.cjs — проверяет в коде, что все потоки счетов пишут в creator_invoices и показывают номер.
- Всего: 130.

## Рост 19:00 (19.12)
- +Requests Screen Designer (product): ai/agents/product/requests-screen-designer-agent.md — проектирует экран «Заявки» для админа: список, фильтры, карточка, поиск по номеру.
- +автоматизация tools/suite-check.cjs — один прогон всех тестов Creator (ui, manage-rich, casino, tech-mode, earn-unsub, invoice-flows) с кратким итогом.
- Всего: 131.

## Рост 20:00 (19.12)
- +Webhook Delivery Auditor (devops): ai/agents/devops/webhook-delivery-auditor-agent.md — каждый цикл проверяет, что вебхук бота принимает message и callback_query.
- +автоматизация tools/webhook-delivery-check.cjs — таблица по ботам: allowed_updates, pending, last_error, ok; exit 1 при отклонении.
- Всего: 132.

## Рост 21:00 (19.12)
- +Web Login QA (qa): ai/agents/qa/web-login-qa-agent.md — проверяет, что веб-версия не висит на «Загрузка профиля...» без входа.
- +автоматизация tools/web-login-check.cjs — 10 проверок /mini и /mini-api без токена, exit 1 при провале.
- Всего: 133.

## Рост 21:30 (19.12, вне :00 по новому правилу пачек)
- +Batch Composer (operations): ai/agents/operations/batch-composer-agent.md — каждые 25 минут сам собирает пачку минимум из 10 задач по 12 типам задач Егора.
- Всего: 134.

## Рост 22:00 (19.12)
- +Callback Live Checker (qa): ai/agents/qa/callback-live-checker-agent.md + tools/live-click.cjs (нажатие без веб-телеграма).
- Всего: 135.

## Рост 23:00 (19.12)
- +Telegram Callback Doctor (devops): ai/agents/devops/telegram-callback-doctor-agent.md — ни одно нажатие не остаётся без ответа.
- Всего: 136.

## Рост 00:00 (20.12)
- +Health Verifier (qa): ai/agents/qa/health-verifier-agent.md — внешние ответы воркера и кэш.
- Всего: 137.

## Рост 01:00 (20.12)
- +Screen Live Verifier (qa): ai/agents/qa/screen-live-verifier-agent.md — экран считается готовым после живого нажатия.
- Всего: 138.

## Рост 02:00 (20.12)
- +Earn Anti-Fraud (product): ai/agents/product/earn-antifraud-agent.md.
- Всего: 139.

## Рост 03:00 (20.12)
- +Web Parity Auditor (qa): ai/agents/qa/web-parity-auditor-agent.md.
- Всего: 140.

## Рост 04:00 (20.12)
- +Label Collision Checker (qa): ai/agents/qa/label-collision-checker-agent.md.
- Всего: 141.

## Рост 05:00 (20.12)
- +Selfcheck Watcher (qa): ai/agents/qa/selfcheck-watcher-agent.md.
- +Автоматизация: .github/workflows/staging-selfcheck.yml каждые 30 минут.
- Всего: 142.

## Рост 06:00 (20.12)
- +Backup Verifier (dev): ai/agents/dev/backup-verifier-agent.md.
- Всего: 143.

## Рост 06:30 (20.12)
- +Deploy Runner (dev): ai/agents/dev/deploy-runner-agent.md, tools/deploy-staging.sh.
- Всего: 144.

## Рост 07:00 (20.12)
- +Daily Metrics Reporter (product): ai/agents/product/daily-metrics-reporter-agent.md.
- Всего: 145.

## Рост 08:00 (20.12)
- +Cost Watch (ops): ai/agents/ops/cost-watch-agent.md.
- Всего: 146.

## Рост 09:00 (20.12)
- +Web Parity Live (qa): ai/agents/qa/web-parity-live-agent.md.
- Всего: 147.

## Рост 10:00 (20.12)
- +Growth Analyst (ops): ai/agents/ops/growth-analyst-agent.md, tools/velocity.cjs.
- Всего: 148.

## Рост 14:00 (20.12)
- +Earnings Report Worker (product): ai/agents/product/earnings-report-worker.md.
- Всего: 149.

## Рост 15:00 (20.12)
- +Screen Smoke Agent (qa): ai/agents/qa/screen-smoke-agent.md, tools/log-deploy.sh.
- Всего: 150.

## Рост 16:00 (20.12)
- +Earn Screens QA (qa): ai/agents/qa/earn-screens-qa-agent.md, tools/check-earn-screens.cjs.
- Всего: 151.

- 152 Cycle Proof Agent — читает PROOF.md, выдаёт «работало деп X/20» и скорость задач/час; автоматизация tools/cycle-proof.cjs в каждом цикле.

## Рост 19:00 (20.12)
- +Earn Report Agent (customer-success): отчёт по подпискам из telegram/*.json, автоматизация tools/subs-report.cjs.
- Всего: 153.

## Рост 03:00 (20.12)
- +Button-Smoke Agent (qa): после каждого деплоя жмёт 20 ключевых экранов на staging и пишет, где текст «Ошибка»; автоматизация tools/button-smoke.cjs.
- Всего: 155.

## Рост 20:00 (20.12)
- +Next Fix Agent (engineering): tools/next-fixes.cjs выдаёт по одной находке на департамент для блока правок.
- Всего: 154.

## 2026-12-20 22:00 — Unsubscribe Scheduler
- Роль: Unsubscribe Scheduler. Каждый цикл запускает `node tools/subs-due.cjs --root /mnt/archil/buffy/work`, находит каналы с истёкшим сроком в botfactory_subs.json и imperia_subs.json и отписывается по аккаунтам.
- Зачем: раньше сроки сверялись вручную по двум JSON, на это уходило до 2 минут за цикл.

## 2026-12-21 07:15 — Data-Live Auditor
- Роль: Data-Live Auditor (engineering). Каждый блок проверяет, что новые функции читают данные из D1 или Telegram API, а не отдают статичный текст: ищет в диффе `creatorbot_topup_fixed.js` обработчики без обращения к `DB`/`fetch` и выдаёт список.
- Зачем: с 08:15 блоки идут с правилом «живые данные». Раньше это проверялось глазами по отчёту чата, до 5 минут за цикл.
- Стоит в работе с блока 08:15.
- Всего: 155.

## 2026-12-21 08:00 — Live-Write Proof
- Роль: Live-Write Proof (engineering). Один прогон `tools/live-write-check.cjs` вставляет по строке в bot_messages, ratings, sessions, creators, читает обратно и удаляет тестовые строки. Печатает PASS/FAIL по каждой таблице.
- Зачем: до этого «живые данные» проверялись на глаз по отчёту чата. Теперь это машинная проверка за один запуск.
- Всего: 156.

## 12:00 (10:00 МСК) — CEO-Gate Runner
- Роль: перед каждым отчётом прогоняет ceo-gate: свежий main + ui, empty-data, live-press, full-walk, wallet-edge + selfcheck staging.
- Первая задача: прогнан 10:00, 7/7 PASS (ui 158/0, cohorts зелёные).
- Инструмент: tools/ceo-gate.cjs.

## 11:30 — Deploy-Log Keeper
- Роль: каждый деплой staging пишет в `ai/memory/deploy-log.md` коммит main, версию воркера и результат selfcheck (ok/fail).
- Зачем: закрывает требование «сверять живой деплой с коммитом» без ручной сверки, 1 минута × каждый блок.
- Инструмент: `tools/deploy-staging.sh` (пишет сам при каждом запуске).
- Первая задача: 11:30 — запись `ef86403 | 3b478f5b | 889/0`.
- Всего: 159.

## 12:00 — Reward-Minute Auditor
- Роль: раз в цикл сверяет минимальную сумму вывода в БД и в тексте кнопки «Вывести»; при расхождении поднимает ALERT.
- Зачем: расхождение суммы = отказ выплаты, живая жалоба; проверка 20 секунд.
- Инструмент: `tools/reward-min-audit.cjs` (проверка `settings.min_withdraw` против текста кнопки).
- Автоматизация скорости: `tools/cycle-gate.cjs` — один прогон node --check + ui + block14-30 перед каждым деплоем (экономит 90 с ручных запусков).
- Первая задача: 12:00 — проверка минимума вывода после блока 14:30.
- Всего: 160.
- +Unsub-Batch Planner (telegram): ai/agents/telegram/unsub-batch-planner.md — распределяет 8 новых аккаунтов по 15-минутным окнам, следит за отпиской через 30 ч.
- +tools/earnings-in-report.cjs: заработок за день в рублях в отчёте подписок (сделано, tools/subs-report.cjs).
- +Miniapp Script Check Agent (devops): ai/agents/devops/miniapp-script-check-agent.md — перед деплоем гоняет `node tools/check-mini-script.cjs`, ловит мёртвый JS на живых по HTTP страницах.
- Автоматизация скорости: `tools/check-mini-script.cjs` — проверка синтаксиса скрипта /mini одной командой (3 с вместо ручного разбора 82 КБ).
- Всего: 161.
- +Copy Final Check Agent (engineering): ai/agents/engineering/copy-final-check-agent.md — ищет заглушки и незаконченные тексты перед приёмкой экранов и шаблонов.
- Автоматизация скорости: `tools/scan-placeholders.cjs` — один прогон, 1 с, показывает все заглушки в коде Creator.
- Всего: 162.
- +Casino Text Guard Agent (engineering): ai/agents/engineering/casino-text-guard-agent.md — держит тексты казино #28 без заглушек.
- Автоматизация скорости: `tools/check-casino-texts.cjs` — 1 с, показывает число заглушек в casino-секции.
- Всего: 163.
- +Release Deploy Agent (engineering): ai/agents/engineering/release-deploy-agent.md — деплой staging одной командой.
- Автоматизация скорости: `tools/deploy-staging.sh` — подтянуть main, тесты, деплой, health за один вызов.
- Всего: 164.
- Основные роли: 20 департаментов переведены в основные роли (CMO, CRO, CCO, CFO, CIRO, CLO, CSO, CDO, Chief Scientist, CPO, Chief Designer, CTO, CAIO, CTO DevOps, CTO Post-Launch, CTO Hardware, CPO Docs, COO, CPeO, CSO Strategy) — см. ai/agents/executive/MAIN-20.md.
- +Decision Office (основная роль #21): ai/agents/executive/decision-office.md, ai/memory/constraints.md — журнал решений, обещаний и запретов.
- +Casino Live Check Agent (post-launch): ai/agents/post-launch/casino-live-check-agent.md — живые нажатия казино после деплоя, 27 игр.
- Автоматизация скорости: tools/check-casino-games.cjs — 27 каталог / 0 без кода за 1 с.
- +Casino Stub Remover (post-launch): ai/agents/post-launch/casino-stub-remover.md — закрывает 31 заглушку в casino-секции.

> **22.12.2026, Егор:** @imperia_tg_bot удалён. Все Telegram-задания и подписки — только @Exchange_BotFactoryBot, каждые 15 минут, на всех трёх аккаунтах, отписка через 48 ч.

- +22.12 21:50 наняты: ai-engineering/cost-watcher, customer-success/onboarding-coach; улучшены: ml-engineer-agent, support-agent.

- +22.12 21:52 наняты: ai-engineering/safety-tester, customer-success/renewal-hunter; улучшены: ml-engineer-agent, support-agent.

- +22.12 22:00 наняты: ai-engineering/dialog-designer, customer-success/feedback-digester; улучшены: ml-engineer-agent, renewal-hunter.

- +22.12 22:02 наняты: ai-engineering/data-labeler, customer-success/vip-care; улучшены: dialog-designer, onboarding-coach.

- +22.12 22:16 наняты: ai-engineering/model-router, customer-success/ticket-triage; улучшены: llm-engineer-agent, renewal-hunter.

- +23.12 00:00 наняты: ai-engineering/prompt-optimizer, customer-success/churn-analyst; улучшены: ai-architect-agent, customer-health-agent.

- +23.12 01:00 наняты: ai-engineering/rag-builder, customer-success/nps-runner; улучшены: cost-watcher, customer-onboarding-agent.

- +23.12 01:46 наняты: ai-engineering/eval-runner, customer-success/faq-builder; улучшены: ai-evaluation-agent, customer-health-agent.

- +23.12 03:00 наняты: ai-engineering/prompt-optimizer-w249721, customer-success/churn-analyst-w249721; улучшены: ai-architect-agent, churn-analyst.

- +23.12 05:00 наняты: ai-engineering/prompt-optimizer-w249722, customer-success/churn-analyst-w249722; улучшены: llm-engineer-agent, nps-runner.

- +23.12 06:06 наняты: ai-engineering/safety-tester-w249722, customer-success/renewal-hunter-w249722; улучшены: ai-architect-agent, churn-analyst.

- +23.12 12:58 наняты: ai-engineering/model-router-w249725, customer-success/ticket-triage-w249725; улучшены: prompt-optimizer, renewal-expansion-agent.

- +23.12 20:10 наняты: ai-engineering/safety-tester-w249729, customer-success/renewal-hunter-w249729; улучшены: dialog-designer, customer-onboarding-agent.

- +24.12 00:56 наняты: ai-engineering/model-router-w249731, customer-success/ticket-triage-w249731; улучшены: ml-engineer-agent, nps-runner.

- +24.12 05:17 наняты: ai-engineering/rag-builder-w249734, customer-success/nps-runner-w249734; улучшены: model-router-w249725, renewal-expansion-agent.

- +24.12 12:09 наняты: ai-engineering/safety-tester-w249737, customer-success/renewal-hunter-w249737; улучшены: dialog-designer, customer-onboarding-agent.

- +24.12 18:11 наняты: ai-engineering/safety-tester-w249740, customer-success/renewal-hunter-w249740; улучшены: safety-tester, ticket-triage.

- +24.12 19:29 наняты: ai-engineering/rag-builder-w249741, customer-success/nps-runner-w249741; улучшены: cost-watcher, churn-analyst-w249722.

- +25.12 00:26 наняты: ai-engineering/dialog-designer-w249743, customer-success/feedback-digester-w249743; улучшены: prompt-optimizer, renewal-expansion-agent.

- +25.12 04:35 наняты: ai-engineering/data-labeler-w249745, customer-success/vip-care-w249745; улучшены: rag-builder-w249741, renewal-hunter-w249740.

- +25.12 11:07 наняты: ai-engineering/prompt-optimizer-w249749, customer-success/churn-analyst-w249749; улучшены: llm-engineer-agent, nps-runner.

- +25.12 18:43 наняты: ai-engineering/data-labeler-w249752, customer-success/vip-care-w249752; улучшены: prompt-optimizer-w249721, renewal-hunter.

- +25.12 23:54 наняты: ai-engineering/cost-watcher-w249755, customer-success/onboarding-coach-w249755; улучшены: model-router-w249731, renewal-expansion-agent.

- +26.12 03:55 наняты: ai-engineering/cost-watcher-w249757, customer-success/onboarding-coach-w249757; улучшены: safety-tester-w249729, vip-care.

- +26.12 09:59 наняты: ai-engineering/cost-watcher-w249760, customer-success/onboarding-coach-w249760; улучшены: safety-tester, ticket-triage-w249725.

## Дневная норма компании (26.12.2026, требование Егора)
Для 262 сотрудников суммарно по всем проектам, все отделы и руководство вместе:
- Запланировано: 786–1310 задач в день.
- Выполнено: 524–917 задач в день.
- Не выполнено: 262–393 задач в день.
Считаем по kanopy: каждая задача — вклад сотрудника, итог за день по всем проектам.

- +26.12 17:04 наняты: ai-engineering/prompt-optimizer-w249764, customer-success/churn-analyst-w249764; улучшены: cost-watcher-w249757, customer-health-agent.

- +26.12 21:51 наняты: ai-engineering/cost-watcher-w249766, customer-success/onboarding-coach-w249766; улучшены: cost-watcher-w249755, churn-analyst-w249749.

- +27.12 01:38 наняты: ai-engineering/eval-runner-w249768, customer-success/faq-builder-w249768; улучшены: cost-watcher, churn-analyst-w249722.

- +27.12 04:55 наняты: ai-engineering/model-router-w249769, customer-success/ticket-triage-w249769; улучшены: data-labeler, faq-builder.

- +27.12 11:18 наняты: ai-engineering/rag-builder-w249773, customer-success/nps-runner-w249773; улучшены: rag-builder-w249741, ticket-triage-w249725.

- +27.12 18:31 наняты: ai-engineering/data-labeler-w249776, customer-success/vip-care-w249776; улучшены: rag-builder-w249734, support-agent.

- +27.12 23:03 наняты: ai-engineering/prompt-optimizer-w249779, customer-success/churn-analyst-w249779; улучшены: cost-watcher-w249757, churn-analyst-w249764.

- +28.12 02:54 наняты: ai-engineering/model-router-w249780, customer-success/ticket-triage-w249780; улучшены: prompt-optimizer-w249722, renewal-hunter-w249722.

- +28.12 07:55 наняты: ai-engineering/cost-watcher-w249783, customer-success/onboarding-coach-w249783; улучшены: ai-architect-agent, churn-analyst.

- +28.12 15:46 наняты: ai-engineering/cost-watcher-w249787, customer-success/onboarding-coach-w249787; улучшены: prompt-optimizer, renewal-hunter.

- +28.12 16:57 наняты: ai-engineering/model-router-w249787, customer-success/ticket-triage-w249787; улучшены: dialog-designer, nps-runner-w249734.

- +29.12 02:41 наняты: ai-engineering/data-labeler-w249792, customer-success/vip-care-w249792; улучшены: dialog-designer-w249743, nps-runner-w249741.

- +29.12 07:59 наняты: ai-engineering/cost-watcher-w249795, customer-success/onboarding-coach-w249795; улучшены: dialog-designer-w249743, nps-runner-w249773.

- +29.12 16:26 наняты: ai-engineering/dialog-designer-w249799, customer-success/feedback-digester-w249799; улучшены: prompt-optimizer-w249722, renewal-hunter-w249740.

- +29.12 23:55 наняты: ai-engineering/cost-watcher-w249803, customer-success/onboarding-coach-w249803; улучшены: rag-builder-w249773, ticket-triage-w249787.

- +30.12 04:47 наняты: ai-engineering/model-router-w249805, customer-success/ticket-triage-w249805; улучшены: cost-watcher-w249755, churn-analyst-w249749.

- +30.12 11:59 наняты: ai-engineering/cost-watcher-w249809, customer-success/onboarding-coach-w249809; улучшены: dialog-designer-w249743, onboarding-coach.

- +30.12 19:56 наняты: ai-engineering/cost-watcher-w249813, customer-success/onboarding-coach-w249813; улучшены: model-router-w249787, renewal-hunter-w249722.

- +31.12 01:41 наняты: ai-engineering/eval-runner-w249816, customer-success/faq-builder-w249816; улучшены: prompt-optimizer-w249749, ticket-triage.

- +31.12 06:06 наняты: ai-engineering/safety-tester-w249818, customer-success/renewal-hunter-w249818; улучшены: cost-watcher-w249813, feedback-digester-w249743.

- +31.12 10:05 наняты: ai-engineering/safety-tester-w249820, customer-success/renewal-hunter-w249820; улучшены: rag-builder-w249773, ticket-triage-w249787.

- +31.12 12:02 наняты: ai-engineering/safety-tester-w249821, customer-success/renewal-hunter-w249821; улучшены: data-labeler-w249745, nps-runner.

- +31.12 13:04 наняты: ai-engineering/prompt-optimizer-w249822, customer-success/churn-analyst-w249822; улучшены: model-router-w249787, renewal-hunter-w249722.

- +31.12 16:05 наняты: ai-engineering/safety-tester-w249823, customer-success/renewal-hunter-w249823; улучшены: cost-watcher-w249813, feedback-digester.

- +31.12 16:48 наняты: ai-engineering/model-router-w249823, customer-success/ticket-triage-w249823; улучшены: cost-watcher-w249766, churn-analyst-w249822.

- +31.12 17:01 наняты: ai-engineering/prompt-optimizer-w249824, customer-success/churn-analyst-w249824; улучшены: rag-builder-w249773, ticket-triage-w249769.

- +31.12 17:32 наняты: ai-engineering/eval-runner-w249824, customer-success/faq-builder-w249824; улучшены: safety-tester-w249818, vip-care-w249745.

- +31.12 17:35 наняты: ai-engineering/eval-runner-w249824, customer-success/faq-builder-w249824; улучшены: safety-tester-w249818, vip-care-w249745.

- +31.12 19:46 наняты: ai-engineering/cost-watcher-w249825, customer-success/onboarding-coach-w249825; улучшены: cost-watcher-w249809, faq-builder-w249768.

- +31.12 20:18 наняты: ai-engineering/dialog-designer-w249825, customer-success/feedback-digester-w249825; улучшены: cost-watcher-w249766, churn-analyst-w249822.

- +31.12 21:05 наняты: ai-engineering/prompt-optimizer-w249826, customer-success/churn-analyst-w249826; улучшены: model-router-w249823, renewal-hunter-w249722.

- +31.12 21:25 наняты: ai-engineering/rag-builder-w249826, customer-success/nps-runner-w249826; улучшены: model-router-w249805, renewal-expansion-agent.

- +02.01 00:34 наняты: ai-engineering/data-labeler-w249839, customer-success/vip-care-w249839; улучшены: rag-builder-w249826, ticket-triage-w249769.

- +02.01 05:13 наняты: ai-engineering/prompt-optimizer-w249842, customer-success/churn-analyst-w249842; улучшены: cost-watcher, churn-analyst-w249722.

- +02.01 12:12 наняты: ai-engineering/safety-tester-w249845, customer-success/renewal-hunter-w249845; улучшены: ai-architect-agent, churn-analyst.
