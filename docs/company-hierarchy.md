# BOTFACTORY-OC: иерархия компании

Живая карта: кто кому подчиняется, какие 25 департаментов и 276 ролей работают (262 роли департаментов + 14 ролей отряда «Правление» из auto-company), как идёт работа. Обновляется по файлам `ai/agents/` и `ai/board/`.

## Верхний уровень

```mermaid
flowchart TD
  F["Основатель (Founder): деньги, доступы, стратегия"] --> CEO["CEO: ведёт компанию каждый день"]
  CEO --> CO["СО-ФОУНДЕР: develops стратегию, проверяет, отчитывается"]
  CO --> D0["25 департаментов"]
  CEO --> QA["Контроль качества: каждая задача проверяется живьём"]
  QA --> D0
```

## 25 департаментов и число ролей

```mermaid
flowchart LR
  CO["СО-ФОУНДЕР"]
  CO --> D0["ИИ-инженерия: 47"]
  CO --> D1["Успех клиентов: 47"]
  CO --> D2["Данные и аналитика: 5"]
  CO --> D3["Дизайн: 10"]
  CO --> D4["Разработка: 2"]
  CO --> D5["DevOps: 13"]
  CO --> D6["Документация: 3"]
  CO --> D7["Инженерия: 16"]
  CO --> D8["Руководство: 20"]
  CO --> D9["Финансы: 6"]
  CO --> D10["Рост: 2"]
  CO --> D11["Устройства и LTE: 4"]
  CO --> D12["Персонал: 4"]
  CO --> D13["Инвесторы: 3"]
  CO --> D14["Юристы: 4"]
  CO --> D15["Маркетинг: 4"]
  CO --> D16["Операции: 8"]
  CO --> D17["Опс: 2"]
  CO --> D18["Поддержка после запуска: 13"]
  CO --> D19["Продукт: 10"]
  CO --> D20["QA: 13"]
  CO --> D21["Исследования: 4"]
  CO --> D22["Продажи: 4"]
  CO --> D23["Безопасность: 5"]
  CO --> D24["Стратегия: 4"]
```

## Три уровня работы одновременно

```mermaid
flowchart TD
  W["Работа компании"] --> O["Уровень 1: операционные задачи: баги, кнопки, экраны, тесты"]
  W --> P["Уровень 2: крупные проекты: Creator, Sura, CRM, заработок, подписки"]
  W --> G["Уровень 3: глобальные инициативы: новые продукты, рынки, партнёрства"]
  O --> C["Каждые 15 минут: цикл, проверка, отчёт"]
  P --> C
  G --> C
```

## Как идёт работа

```mermaid
flowchart LR
  K["kanopy: Сделать"] --> W2["В работе (до 100 задач)"]
  W2 --> A["GitHub Actions: живая проверка кнопок каждые 15 минут"]
  W2 --> G2["Бесплатные шлюзы: готовят решение"]
  A --> Dn["Готово: только после проверки"]
  G2 --> A
  Dn --> R["Отчёт Founder: PDF в 21:00 МСК"]
```

## Все роли по департаментам

### ИИ-инженерия (ai-engineering): 47

- ai-architect-agent
- ai-evaluation-agent
- cost-watcher-w249755
- cost-watcher-w249757
- cost-watcher-w249760
- cost-watcher-w249766
- cost-watcher-w249783
- cost-watcher-w249787
- cost-watcher-w249795
- cost-watcher-w249803
- cost-watcher-w249809
- cost-watcher-w249813
- cost-watcher
- data-labeler-w249745
- data-labeler-w249752
- data-labeler-w249776
- data-labeler-w249792
- data-labeler
- dialog-designer-w249743
- dialog-designer-w249799
- dialog-designer
- eval-runner-w249768
- eval-runner
- llm-engineer-agent
- ml-engineer-agent
- model-router-w249725
- model-router-w249731
- model-router-w249769
- model-router-w249780
- model-router-w249787
- model-router-w249805
- model-router
- prompt-optimizer-w249721
- prompt-optimizer-w249722
- prompt-optimizer-w249749
- prompt-optimizer-w249764
- prompt-optimizer-w249779
- prompt-optimizer
- rag-builder-w249734
- rag-builder-w249741
- rag-builder-w249773
- rag-builder
- safety-tester-w249722
- safety-tester-w249729
- safety-tester-w249737
- safety-tester-w249740
- safety-tester

### Успех клиентов (customer-success): 47

- churn-analyst-w249721
- churn-analyst-w249722
- churn-analyst-w249749
- churn-analyst-w249764
- churn-analyst-w249779
- churn-analyst
- customer-health-agent
- customer-onboarding-agent
- faq-builder-w249768
- faq-builder
- feedback-digester-w249743
- feedback-digester-w249799
- feedback-digester
- nps-runner-w249734
- nps-runner-w249741
- nps-runner-w249773
- nps-runner
- onboarding-coach-w249755
- onboarding-coach-w249757
- onboarding-coach-w249760
- onboarding-coach-w249766
- onboarding-coach-w249783
- onboarding-coach-w249787
- onboarding-coach-w249795
- onboarding-coach-w249803
- onboarding-coach-w249809
- onboarding-coach-w249813
- onboarding-coach
- renewal-expansion-agent
- renewal-hunter-w249722
- renewal-hunter-w249729
- renewal-hunter-w249737
- renewal-hunter-w249740
- renewal-hunter
- support-agent
- ticket-triage-w249725
- ticket-triage-w249731
- ticket-triage-w249769
- ticket-triage-w249780
- ticket-triage-w249787
- ticket-triage-w249805
- ticket-triage
- vip-care-w249745
- vip-care-w249752
- vip-care-w249776
- vip-care-w249792
- vip-care

### Данные и аналитика (data): 5

- analytics-engineer-agent
- d1-reads-reducer
- data-engineer-agent
- data-governance-agent
- data-scientist-agent

### Дизайн (design): 10

- accessibility-agent
- design-system-agent
- inline-to-text-ui-agent
- interaction-designer-agent
- menu-entry-guardian-agent
- miniapp-creator-agent
- rich-ui-auditor-agent
- ui-designer-agent
- ux-research-agent
- widget-watermark-qa-agent

### Разработка (dev): 2

- backup-verifier-agent
- deploy-runner-agent

### DevOps (devops): 13

- button-smoke-agent
- cicd-engineer-agent
- cron-ops-agent
- data-restore-agent
- kanopy-export-guard
- miniapp-script-check-agent
- platform-engineer-agent
- release-engineer-agent
- release-gate-agent
- site-reliability-agent
- speed-agent
- telegram-callback-doctor-agent
- webhook-delivery-auditor-agent

### Документация (documentation): 3

- api-documentation-agent
- knowledge-base-agent
- technical-writer-agent

### Инженерия (engineering): 16

- api-architect
- backend-engineer
- casino-text-guard-agent
- cloud-engineer
- company-requisites-agent
- copy-final-check-agent
- database-engineer
- frontend-engineer
- mobile-engineer
- performance-engineer
- qa-buttons-agent
- qa-engineer
- refactoring-agent
- release-deploy-agent
- software-architect
- webhook-integrations-agent

### Руководство (executive): 20

- ai-cofounder-agent
- cfo-agent
- chief-data-officer-agent
- chief-designer-agent
- chief-legal-officer-agent
- chief-of-staff-agent
- chief-people-officer-agent
- chief-scientist-agent
- chief-security-officer-agent
- cmo-agent
- coo-agent
- cpo-agent
- cro-agent
- cto-agent
- cycle-metric
- decision-office
- legal-links
- release-gate
- security-text-guard
- stub-hunter

### Финансы (finance): 6

- accounting-agent
- cost-optimization-agent
- financial-planning-agent
- invoice-expiry-watchdog-agent
- payments-reconciliation-agent
- revenue-billing-agent

### Рост (growth): 2

- earnings-tasks-hunter
- retention-analyst-agent

### Устройства и LTE (hardware): 4

- electrical-engineer-agent
- firmware-engineer-agent
- hardware-test-agent
- mechanical-engineer-agent

### Персонал (hr): 4

- culture-agent
- onboarding-agent
- performance-growth-agent
- recruiting-agent

### Инвесторы (investor-relations): 3

- board-governance-agent
- cap-table-agent
- investor-reporting-agent

### Юристы (legal): 4

- compliance-agent
- contract-agent
- ip-patent-agent
- privacy-terms-agent

### Маркетинг (marketing): 4

- brand-communications-agent
- content-marketing-agent
- growth-marketing-agent
- seo-agent

### Операции (operations): 8

- ad-window-watchdog-agent
- batch-composer-agent
- knowledge-management-agent
- process-optimization-agent
- project-management-agent
- self-improvement-agent
- telegram-tasks-agent
- vendor-management-agent

### Опс (ops): 2

- cost-watch-agent
- growth-analyst-agent

### Поддержка после запуска (post-launch): 13

- api-compatibility-agent
- bug-triage-agent
- casino-live-check-agent
- casino-stub-remover
- database-maintenance-agent
- dependency-update-agent
- documentation-maintenance-agent
- infrastructure-health-agent
- maintenance-manager
- performance-monitoring-agent
- regression-agent
- security-patch-agent
- technical-debt-agent

### Продукт (product): 10

- customer-journey-agent
- daily-metrics-reporter-agent
- earn-antifraud-agent
- earnings-report-worker
- feature-prioritization-agent
- metrics-keeper-agent
- mvp-planning-agent
- product-manager
- requests-screen-designer-agent
- user-story-agent

### QA (qa): 13

- callback-live-checker-agent
- casino-smoke-agent
- earn-screens-qa-agent
- full-suite-agent
- health-verifier-agent
- info-screen-verifier
- label-collision-checker-agent
- screen-live-verifier-agent
- screen-smoke-agent
- selfcheck-watcher-agent
- web-login-qa-agent
- web-parity-auditor-agent
- web-parity-live-agent

### Исследования (research): 4

- competitor-analysis-agent
- market-research-agent
- opportunity-ranking-agent
- problem-discovery-agent

### Продажи (sales): 4

- account-executive-agent
- deal-desk-agent
- prospecting-agent
- sales-engineer-agent

### Безопасность (security): 5

- compliance-privacy-agent
- penetration-testing-agent
- security-architect-agent
- security-gate-agent
- vulnerability-management-agent

### Стратегия (strategy): 4

- business-model-pricing-agent
- business-strategy-agent
- fundraising-agent
- go-to-market-agent

Всего ролей: 276 = 262 роли департаментов + 14 ролей отряда «Правление» (executive board, из auto-company). Департаментов: 25 (не менялись). Источник: https://github.com/vana30421-cpu/BOTFACTORY-OC/tree/main/ai/agents

### Правление (executive board): 14 — Правление, из auto-company

Роли лежат в `ai/board/agents/`, реестр: `ai/board/roles.json`. Департаменты не меняются.

- ceo-bezos — CEO (Джефф Безос) — Правление, из auto-company
- cto-vogels — CTO (Вернер Фогельс) — Правление, из auto-company
- critic-munger — Обратное мышление (Чарли Мангер) — Правление, из auto-company
- product-norman — Продуктовый дизайн (Дон Норман) — Правление, из auto-company
- ui-duarte — UI-дизайн (Матиас Дуарте) — Правление, из auto-company
- interaction-cooper — Взаимодействие (Алан Купер) — Правление, из auto-company
- fullstack-dhh — Фулстек (DHH) — Правление, из auto-company
- qa-bach — QA (Джеймс Бах) — Правление, из auto-company
- devops-hightower — DevOps/SRE (Келси Хайтауэр) — Правление, из auto-company
- marketing-godin — Маркетинг (Сет Годин) — Правление, из auto-company
- operations-pg — Операции (Пол Грэм) — Правление, из auto-company
- sales-ross — Продажи (Аарон Росс) — Правление, из auto-company
- cfo-campbell — CFO (Патрик Кэмпбелл) — Правление, из auto-company
- research-thompson — Исследования (Бен Томпсон) — Правление, из auto-company
