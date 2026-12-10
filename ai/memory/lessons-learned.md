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


## 2026-12-10 — BOTFACTORY autonomous CEO design
- **Observed:** CompanyOS has an effective request-oriented Python orchestrator and ephemeral agent instances, but not a deployed always-on scheduler/queue or durable cloud control plane for autonomous work between user requests.
- **Preventive action:** distinguish architecture/specification from verified operation; require persistent task state, idempotent queue handling, provider budgets, approval gates, pause/resume, and a staging soak test before claiming 24/7 autonomy.
- **Provider constraint:** Cloudflare Workers AI and Gemini Free quotas are finite; Gemini Free data may be used to improve Google's products, so sensitive customer and production data must be excluded.
- **Metric:** scheduled cycles completed with durable checkpoints, bounded spend, no overlapping CEO lease, and verified recovery after restart.
