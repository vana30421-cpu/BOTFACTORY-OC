# Lessons Learned

**Scope:** what worked and what failed, company-wide, long-lived.

## What's stored
For each completed project, incident, or experiment: what worked, what failed, technical debt created, customer feedback, and process improvements.

## Lifetime
Permanent — this is the compounding asset of the company.

## Writers / readers
Written by the [Continuous Improvement Engine](../orchestration/continuous-improvement-engine.md) after every outcome; read by the [Planner](../orchestration/planner.md) so past mistakes are not repeated.

## Rule
**Failure without a recorded lesson is unacceptable.** Every retrospective and [incident report](../../handbook/templates/documents/incident-report.md) contributes here.


## 2026-12-10 — Separate connector requests from runtime executions
- **Observed:** a ChatGPT connector request is not a CompanyOS runtime run and cannot truthfully be inserted into the runtime retrospective as if the orchestrator executed it.
- **Preventive action:** record external project requests in the project request ledger with their source; reserve runtime ledger/improvement journal for actual orchestrator runs.
- **Metric:** audit events whose execution surface and provenance are explicit.

## Самосовершенствование и саморазвитие (обязательно)

- После каждого ответа обязателен разбор самосовершенствования и саморазвития.
- Обязательно внедрять исправления по итогам разбора.
