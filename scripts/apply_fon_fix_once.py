#!/usr/bin/env python3
"""Одноразовая правка 28.12: импорт urllib.request в dept_runner.py и статус ролей в workers-roster.md."""
p = "scripts/dept_runner.py"
s = open(p, encoding="utf-8").read()
if "import urllib.request" not in s:
    s = s.replace("import subprocess\nimport sys\n",
                  "import subprocess\nimport sys\nimport urllib.request\n", 1)
    open(p, "w", encoding="utf-8").write(s)
    print("dept_runner patched")

p = "ai/orchestration/workers-roster.md"
s = open(p, encoding="utf-8").read()
marker = "## Порядок 28.12.2026 (решение фаундера)"
if marker not in s:
    block = """## Порядок 28.12.2026 (решение фаундера)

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

## Как работает"""
    s = s.replace("## Как работает", block, 1)
    open(p, "w", encoding="utf-8").write(s)
    print("roster patched")
