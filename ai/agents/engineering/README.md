# Engineering Agents

The AI agents for the [engineering department](../../../handbook/departments/engineering/README.md). Each follows the
[standard 11-section agent spec](../agent-template.md); the full registry is in
[ai/agents/README.md](../README.md).

| Agent | Mission |
|---|---|
| [# API Architect Agent](api-architect.md) |  |
| [# Backend Engineer Agent](backend-engineer.md) |  |
| [# Cloud Engineer Agent](cloud-engineer.md) |  |
| [# Database Engineer Agent](database-engineer.md) |  |
| [# Frontend Engineer Agent](frontend-engineer.md) |  |
| [# Mobile Engineer Agent](mobile-engineer.md) |  |
| [# Performance Engineer Agent](performance-engineer.md) |  |
| [# QA Engineer Agent](qa-engineer.md) |  |
| [# Refactoring Agent](refactoring-agent.md) |  |
| [# Software Architect Agent](software-architect.md) |  |

**Customizing:** keep the agents you'll actually run and delete the rest - they are specs, not code. To add
one, run `python scripts/scaffold.py agent engineering <agent-name>` or copy the
[template](../agent-template.md). See [CUSTOMIZE.md](../../../CUSTOMIZE.md).

## Полный список агентов отдела разработки

| Агент | Файл |
|---|---|
| API Architect | api-architect.md |
| Backend Engineer | backend-engineer.md |
| Casino Text Guard | casino-text-guard-agent.md |
| Cloud Engineer | cloud-engineer.md |
| Company Requisites | company-requisites-agent.md |
| Copy Final Check | copy-final-check-agent.md |
| Database Engineer | database-engineer.md |
| Frontend Engineer | frontend-engineer.md |
| Mobile Engineer | mobile-engineer.md |
| Performance Engineer | performance-engineer.md |
| QA Buttons | qa-buttons-agent.md |
| QA Engineer | qa-engineer.md |
| Refactoring | refactoring-agent.md |
| Release Deploy | release-deploy-agent.md |
| Software Architect | software-architect.md |
| Webhook Integrations | webhook-integrations-agent.md |

## Ответственный и ритм улучшений

- Ответственный за отдел разработки: CTO (executive/cto-agent.md).
- CTO отвечает за улучшения каждые 15 минут и отчитывается перед CEO.
- Постоянные работы отдела: живая проверка кнопок и callback каждые 15 минут; дежурство по «Заработку» и начислениям каждые 15 минут; чистка ошибок воркера каждый час; задачи kanopy «Сделать» → «В работе» → «Готово» после живой проверки каждые 15 минут; ежедневный техотчёт (версии, ошибки, скорость, лимиты D1, бэкапы).
