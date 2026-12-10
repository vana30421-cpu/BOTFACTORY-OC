# Always-on Autonomous Company Runtime

**Purpose:** Turn the CompanyOS request-oriented orchestrator into a continuously scheduled, durable, observable company operating loop.

This is an architecture and implementation contract. It does not claim that a scheduler, deployed Worker, credentials, or 24/7 execution already exist.

## 1. Runtime model

Separate the system into five layers:
1. Control plane: schedules, policies, budgets, approval states, task queue, and operational status.
2. CEO decision loop: reads company state, selects priorities, delegates bounded work, reviews evidence, and records decisions.
3. Specialist execution: temporary CTO/CFO/CRO/CPO/COO/CMO/Security/QA agents execute individual tasks.
4. Durable memory: canonical task ledger, decision log, metrics snapshots, experiment registry, lessons, and checkpoints.
5. Human control: founder dashboard/report, approval inbox, emergency pause, and audit trail.

Agent instances are ephemeral; company state and work queue are durable. A restart resumes from persisted state, not an in-memory conversation.

## 2. BOTFACTORY Creator environment separation

BOTFACTORY has two distinct Creator environments. This separation is a hard security and operating boundary for every AI agent, workflow, tool, and deployment.

### Creator Test — AI sandbox

- Purpose: the AI's default execution environment for implementation, experiments, regression checks, callback/button testing, feature trials, migrations rehearsals, and QA.
- It has no real users and must contain only synthetic/test users and test data.
- The AI may execute approved, reversible development and testing work here without affecting customers, provided it follows repository rules and least-privilege access.
- Use only test Worker credentials, test bot tokens, test D1 databases, test payment configuration, and test integrations.
- Never send real customer broadcasts, trigger real payments/refunds, or use production secrets from this environment.
- Test data and metrics must never be reported as real customer or business results.

### Creator Production — live customer environment

- Purpose: the live service with real users, customer data, balances, payments, and business activity.
- Treat production as protected and customer-impacting.
- AI access is read-only by default. Any production write, deployment, schema/data mutation, configuration or secret change, customer communication, payment/balance action, or campaign requires explicit founder approval and the applicable project release procedure.
- Never use production as a test environment, even for a quick check.

### Mandatory routing and safeguards

- Every task must declare its target environment (test or production) before tools are selected or work begins.
- If the task is development, debugging, feature implementation, or regression testing, target Creator Test by default.
- Deny production credentials and production mutation tools to ordinary test agents. Keep secrets and resource identifiers separate; do not rely on prompt instructions alone.
- Add environment labels to task records, logs, test reports, deployment artifacts, and memory entries.
- Block a task if the environment is ambiguous, a test tool resolves to production, or test data appears to contain real customer information.
- Production deployment is a separate approval-gated release step after test validation. Passing tests in Creator Test does not itself authorize production deployment.

## 3. Suggested Cloudflare deployment

- Workers Cron Triggers wake the control plane on a fixed cadence.
- Cloudflare Queues dispatch durable asynchronous work with retries and dead-letter handling.
- Durable Objects serialize company-level coordination, lease ownership, and prevent overlapping CEO cycles.
- D1 stores tasks, decisions, approvals, budgets, metrics, and run metadata.
- Workers AI binding provides Cloudflare-hosted inference using an eligible Free-plan model.
- Worker secrets store provider credentials. Never expose them to agent context.
- Logs/analytics/alerts record run IDs, outcomes, latency, provider errors, budget consumption, and escalation state.

Do not run a long workflow inside one Cron request. Cron enqueues a bounded cycle; queue consumers execute bounded tasks and persist checkpoints. Use idempotency keys, leases, bounded retries, backoff, dead-letter queues, and explicit timeout handling.

## 4. Dual-model strategy: Cloudflare Workers AI + Gemini API

### Cloudflare Workers AI
- Primary low-cost provider for routine classification, extraction, summaries, simple planning, and short structured tasks.
- Access through the Workers AI binding in a Cloudflare Worker, not by exposing account credentials to agents.
- Select a model currently available on the account's plan; verify availability and usage limits before activation.
- Enforce a daily inference budget and graceful degradation when quota or capacity is exhausted.

### Google Gemini API (Google AI Studio)
- Secondary model for deeper reasoning, architecture reviews, complex planning, code review, and independent challenge of high-impact proposals.
- Use the official Gemini API endpoint and a server-side secret named GEMINI_API_KEY.
- Use a model explicitly available on the account's free tier; do not hardcode a model name without checking current availability.
- Add request/token budgets, timeouts, retry/backoff, rate-limit handling, and a circuit breaker.
- The free tier has limited model access and rate limits. Google states that free-tier content may be used to improve its products; do not send customer personal data, credentials, payment data, proprietary secrets, or confidential production records to that tier.

### Routing and fallback
- Route routine low-risk work to Cloudflare Workers AI.
- Escalate complex tasks to Gemini when within budget and policy.
- For high-impact proposals, require a second independent review; a second model is an additional reviewer, not an authority override.
- If one provider is unavailable, retry safely and then fall back only to a configured eligible provider.
- If both are unavailable, preserve the task and checkpoint; do not silently substitute mock output or claim completion.
- Store provider/model, usage, latency, and outcome metadata, but never store API keys or raw sensitive prompts in telemetry.

## 5. Continuous CEO cycle

Each bounded cycle:
1. Acquire a company-level lease; skip if another cycle is active.
2. Load company charter, objectives, approved scope, latest metrics, open tasks, decisions, lessons, and pending approvals.
3. Check operational health, queue age, error rates, provider quotas, and budget.
4. Detect changes, risks, revenue opportunities, customer pain, and roadmap blockers.
5. Rank work by customer value, expected contribution margin, confidence, urgency, effort, reversibility, and risk.
6. Create a bounded task DAG and assign specialist agents.
7. Execute only tasks whose permissions and prerequisites are satisfied, using the explicitly declared environment.
8. Run independent QA, security, and domain review as required.
9. Persist artifacts, evidence, decisions, usage, and checkpoint.
10. Update the improvement backlog; do not rewrite shared policy or grant new permissions autonomously.
11. Release the lease and emit a concise status report.

Bound every cycle by wall-clock time, task count, model tokens, provider cost, retry count, and daily budget. No unbounded self-triggering loop.

## 6. Autonomy and approval policy

### May run autonomously
- Read-only research and analysis.
- Internal reports, plans, documentation, tests, and proposals.
- Create isolated feature branches and draft pull requests.
- Reversible changes in Creator Test using isolated test resources and synthetic data.
- Non-customer-facing staging work only when project-specific release rules permit it.

### Requires founder approval
- Any production deployment or rollback affecting customers.
- Real payments, balances, refunds, transfers, or financial commitments.
- Production D1 data/schema changes and secret/config changes.
- Legal commitments, contracts, public claims, pricing changes, and customer-impacting campaigns.
- Security-sensitive changes, permission expansion, or disabling safeguards.
- Irreversible actions or any action outside the explicit task grant.

Existing BOTFACTORY repository rules remain authoritative. This architecture does not override them.

## 7. Memory and self-improvement

Persist structured records for company state, tasks, decisions, metrics, experiments, lessons, and provider usage. Metrics must include definition, source, time window, and measured/estimated flag. Task records need owner, scope, target environment, status, idempotency key, attempts, artifacts, and checkpoint.

Keep test and production memory logically separated. Test observations, synthetic-user behavior, and QA results must not be merged into production customer memory or financial reporting. Production facts may be read into a restricted analysis context only when authorized and privacy-safe.

After every completed or blocked task, record a retrospective. Changes to prompts, workflows, standards, or runtime code must be proposed, versioned, tested, reviewed, and approved according to repository governance. Never modify model weights or silently rewrite governance.

## 8. Financial growth measurement

Use the BOTFACTORY Growth & Resilience Charter. Report month-over-month revenue growth against +15% minimum, +30% target, and +50% ambitious objective, while showing absolute revenue, contribution margin, refunds, retention, and cash reserve. Only verified production business data counts toward company financial KPIs; test activity is excluded. Never optimize top-line revenue at the expense of sustainable economics.

## 9. Required implementation milestones

1. Provider adapters: Cloudflare Workers AI and Gemini, with unit tests and provider health checks.
2. Durable control plane: D1 schema/migrations, task queue, leases, idempotency, checkpoints, retries, dead-letter queue.
3. Scheduler: Cron-to-queue dispatch, no overlapping CEO cycles, bounded cadence.
4. Tool permissions: least-privilege GitHub and project tools; read-only by default; separate approval-gated mutation tools.
5. CEO cycle: metric ingestion, opportunity discovery, delegation, review, memory updates.
6. Observability: dashboard, budget limits, alerts, audit trail, pause/resume.
7. Creator Test validation: provider outages, quota exhaustion, duplicate queue delivery, worker restarts, lease expiry, partial failures, approval blocks, and environment-isolation tests using synthetic data.
8. Production readiness: only after security review, tested recovery, budget controls, and explicit founder approval.

## 10. Definition of operational 24/7

Do not call the company autonomous until evidence confirms:
- A deployed scheduler wakes the system without a user request.
- Queue tasks survive restarts and retry safely.
- Durable state and checkpoints restore incomplete work.
- Provider quotas and spend are enforced.
- CEO cycles cannot overlap or run without bounds.
- Creator Test and Creator Production are technically isolated, with production mutations approval-gated.
- Alerts and a human pause mechanism work.
- A multi-hour Creator Test soak test completes with auditable results.
