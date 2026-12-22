## Self-development playbook — 2026-12-16
- Status: IN_PROGRESS.
- Added handbook/guides/self-development.md defining the continuous improvement loop tied to GitHub repository vana30421-cpu/BOTFACTORY-OC.
- Next: apply the loop after each task and publish verified lessons to main.

## Owner follow-up — user-facing ownership and time reporting — 2026-12-11
- Status: GOVERNANCE UPDATE IN PROGRESS.
- User requires every update to state who is accountable, which actual staff/agents execute each workstream, who independently reviews, who speaks to the user, and time/ETA.
- DRI: project CEO by default; exactly one accountable owner per request. CEO is the single user-facing spokesperson; specialists report evidence to CEO.
- Each workstream tracks owner, actually activated contributors, reviewer, deliverable/acceptance criteria, status, ISO 8601 start/checkpoint timestamps with timezone, measured elapsed time, ETA basis/confidence, blocker, and next action.
- Separate measured elapsed from forecast remaining time; show critical path and parallel ETAs; reforecast with reason after scope/dependency changes.
- Never invent agents, timing, deadlines, background execution, or notifications. If telemetry is absent, mark NOT INSTRUMENTED. A requested countdown is not a promise.
- Governance sources: handbook/governance/communication-rules.md and universal-output-format.md.

## Owner follow-up — AI workforce activation audit — 2026-12-11
- Status: IN_PROGRESS. GitHub Issues are disabled for this repository (API returned 410); this TASKS.md is the canonical tracker.
- User feedback: work quality is acceptable, but not all staff roles appear to participate. Audit actual runtime reachability, selection, delegation, execution, artifacts and independent review. Agent definitions alone are not evidence of work.
- Required: map every registered role to a valid routing path or documented dormant reason; fix registry/index/capability matching and orchestration gaps; prove parallel execution, result collection, failure reporting and truthful completion statuses with deterministic tests.
- Do not launch every agent indiscriminately. Activate relevant staff for the task; maintain founder approval boundaries.
- Complete in one continuous cycle; update memory, request ledger, improvement journal and test evidence. No interim “not completed” lists.

## MARS / Kaizen completion checkpoint — 2026-12-10
- Status: MERGED TO MAIN / RUNTIME CI PASS / DOCS CI PASS.
- PR #1 merged as `ec5f4ab69ceaba51ad247309d68b2609adc55641`; current main HEAD at audit: `8eda791ca19d3cf11ff5817a4b3491d69532fedf`.
- Runtime test run `48523112345`: PASS; Docs run `48523112346`: PASS.
- Confirmed MARS workbench, Goal Keeper, project-context refresh, append-only runtime request ledger and evidence-based improvement journal on main.
- This ChatGPT connector request is logged separately; it is not represented as a CompanyOS runtime execution.
- No deployment or production-side change.

# BOTFACTORY-OC — Project Task State

> Canonical task/checkpoint file for this repository. GitHub source and CI remain implementation truth.

## Project lock
- Repository: https://github.com/vana30421-cpu/BOTFACTORY-OC
- Default branch: `main`
- Project registry: `ai/memory/project-registry.json`
- Project memory: `ai/memory/project-memory.md`
- Request ledger: `ai/memory/request-ledger.jsonl`
- Universal request protocol: `handbook/governance/request-execution-standard.md`

## Completed task: Universal project memory and request lifecycle
- ID: `universal-memory-20261210`
- Status: DONE / MERGED TO MAIN / RUNTIME CI PASS / DOCS CI PASS
- Merged PR #1: https://github.com/vana30421-cpu/BOTFACTORY-OC/pull/1
- Merge commit: `ec5f4ab69ceaba51ad247309d68b2609adc55641`
- Objective: implement fresh context refresh, scoped persistent memory, request ledger, canonical task checkpoints and evidence-based continuous improvement for every project.
- Scope: governance standard, memory registry/template/schema, Memory Manager/lifecycle wiring, runtime append-only execution ledger and tests.
- Acceptance criteria:
  - Every runtime request creates one compact, privacy-conscious JSONL event.
  - Memory retrieval remains scoped and memory promotion remains policy-gated.
  - Every external project request follows the repository refresh/read/verify/persist/learn protocol.
  - No secrets or full prompts are persisted.
  - Runtime tests pass and PR diff is independently reviewed.
- Implemented: governance protocol; project registry; project memory template; request-ledger schema and seed event; Memory Manager and lifecycle rules; runtime ledger with tests, enabled by default under `.companyos/runs/request-ledger.jsonl`.
- Read-back: all 15 changed/added files fetched successfully from the feature branch.
- Branch comparison at PR creation: 18 commits ahead, 0 behind main.
- Verification: GitHub read-back PASS; runtime suite PASS (229 tests, run `48523112345`); Docs CI PASS (run `48523112346`); PR merged.
- Safety: no production deployments, destructive actions, secrets, or external provider calls.
- Follow-up: monitor request-ledger/improvement-journal write health and preserve the distinction between connector requests and runtime executions.


### Final ledger verification checkpoint — 2026-12-10
- Request-ledger event read-back: PASS; source evidence and separate runtime-test NOT RUN status recorded.
- Latest request-ledger commit: `e17c31f534d316a9462d7c65406af91d8484f65a`; latest branch comparison: 21 ahead / 0 behind main.
- Superseded: PR #1 was merged as `ec5f4ab69ceaba51ad247309d68b2609adc55641`; runtime tests and Docs CI passed as recorded below.


## MARS-inspired deterministic runtime + Kaizen — 2026-12-10
- Status: MERGED TO MAIN / RUNTIME CI PASS / DOCS CI PASS.
- Added MARS-inspired workbench, Goal Keeper, project context cache/freshness policies and populated BOTFACTORY-OC project memory.
- Runtime now refreshes file-backed memory from disk before each request; stale removed/renamed memory chunks are cleared from the retrieval index.
- Added persistent `improvement-journal.jsonl` per runtime run: records outcomes, failed tasks, rework, review verdicts, sanitized errors and preventive candidates; no automatic policy/source mutation.
- Request ledger now records review verdicts and improvement candidate count.
- Added tests for memory refresh and retrospective persistence/redaction; added PR-triggered Python 3.12 runtime test workflow.
- Multi-model arena is optional/configurable; no default paid LLM calls. No model-weight self-training. Shared memory promotion remains policy-gated.
- Checks: GitHub read-back PASS; runtime test suite PASS; Docs CI PASS; PR merged; no deployment.

- Final verification: runtime CI PASS (229 tests) and Docs check PASS on the pre-merge source/docs commits; PR #1 merged via squash as `ec5f4ab69ceaba51ad247309d68b2609adc55641`.
- Independent review: runtime refresh is per request; improvement journal is append-only and redacts common credential patterns; memory promotion remains gated; Windows absolute path test fixed cross-platform; no production deployment.

### Merge checkpoint — 2026-12-10
- Status: MERGED TO MAIN / RUNTIME CI PASS / DOCS CI PASS.
- PR #1 merged via squash; merge commit: `ec5f4ab69ceaba51ad247309d68b2609adc55641`.
- Runtime suite: 229 tests PASS on final pre-merge source commit `a9d34dc1747c82bd484ba182dd053a7d43b9f50f`.
- Docs check: PASS (internal links, structure, authoring conventions) on `0636201ba62e788e3ba05d10184d0dddaf5d1e4e`.
- No production deployment. Runtime improvements are available in main; external ChatGPT requests still require the active agent to execute the repository persistence protocol.


## Connector execution checkpoint — BOTFACTORY Creator seasonal UI — 2026-12-11
- Status: PARTIAL / BOTFACTORY PR #139 updated / staging Worker version 729 verified / native Node and live Telegram E2E pending.
- Applied the project request protocol to active Creator branch `feat/creator-2-ui-redesign-20261210`; BOTFACTORY TASKS and request ledger record implementation, checks, staging deployment and remaining QA.
- BOTFACTORY-OC governance/runtime implementation unchanged; no CompanyOS code changes required.

## Performance initiative — 50× lead-time reduction experiment — 2026-12-11
- Status: IN_PROGRESS / DESIGN EVIDENCE COLLECTED; runtime implementation and benchmarks NOT RUN.
- Objective: reduce time from request intake to verified deliverable by up to 50× on eligible repetitive/low-complexity work, without reducing correctness, security, acceptance criteria, or Founder approval boundaries. 50× is an experimental target, not a blanket promise.
- Verified bottleneck in `runtime/companyos/orchestration/orchestrator.py`: every request currently executes serial PLAN → DECOMPOSE → SELECT → EXECUTE → REVIEW → SYNTHESIZE stages. This means even a one-step request pays for separate planning, decomposition, review, and synthesis provider calls.
- Verified existing capability: `runtime/companyos/orchestration/scheduler.py` already executes independent DAG tasks concurrently, but concurrency is capped by `max_parallel`; `runtime/README.md` documents default limits including max_parallel=4 and max_agents=12.
- Verified policy/runtime gap: `handbook/governance/request-execution-standard.md` and `ai/orchestration/execution-lifecycle.md` already authorize a minimal T0/T1 lifecycle, but the inspected orchestrator pipeline does not yet branch around the mandatory planner/decomposer stages.
- Priority implementation tracks:
  1. Add a deterministic T0/T1 fast path for bounded, low-risk tasks: skip separate Planner/Decomposer calls when a single-task graph and explicit acceptance contract can be built safely; preserve specialist selection, tool grants, result capture, ledger, and truthful status.
  2. Keep independent review for changes where risk/impact warrants it; do not remove security, money, auth, data, production, or irreversible-action gates. For T0 informational/no-change work, use proportionate direct verification.
  3. Add per-stage latency/token/tool-call telemetry and benchmark fixtures by tier; record p50/p95 lead time, first-pass success, rework, and escaped defects.
  4. Optimize context refresh and registry/spec loading with commit-SHA keyed immutable caches only; mutable HEAD/CI/deploy/provider state must always be refreshed.
  5. Tune parallelism from measured provider rate limits and resource budgets; do not simply raise concurrency blindly.
  6. For BOTFACTORY Creator, reuse TASKS checkpoints and branch/PR evidence; batch independent GitHub reads and run targeted tests before full release gates.
- Acceptance criteria:
  - Baseline and optimized runs use the same request fixtures, provider/model, machine, and verification criteria.
  - Fast path is selected only for demonstrably low-risk requests; T2/T3 retain required orchestration and approval gates.
  - Deterministic tests prove routing, task graph, reviewer policy, ledger persistence, cancellation, failure propagation, and no privilege escalation.
  - Benchmarks report actual speedup per tier; claim 50× only for a measured class where the ratio is demonstrated.
  - No increase in rework, escaped defects, skipped required checks, or security findings.
  - Independent code review and runtime CI pass before merge.
- Ownership: CEO is DRI; runtime/architecture owner implements; QA/performance reviewer independently validates. Actual agent instances are NOT INSTRUMENTED for this connector session and must not be reported as active.
- Current evidence sources: `runtime/companyos/orchestration/orchestrator.py` (serial pipeline), `runtime/companyos/orchestration/scheduler.py` (DAG concurrency), `runtime/README.md` (limits), `handbook/governance/request-execution-standard.md` §11, `ai/orchestration/execution-lifecycle.md`.
- Next action: inspect existing runtime tests and config defaults, implement the lowest-risk fast path on a feature branch, then run comparative benchmarks and full runtime tests.
## AI operating modes - 2026-12-17
- Status: IMPLEMENTED (local, not pushed).
- Objective: add frictionless interactive mode and fully autonomous mode, simultaneous operation, shared queue/lease state, free local and backup schedulers, and tests.
- Scope: ai/orchestration/ai-operating-modes.md, ai/orchestration/ai-modes.config.json, ai/memory/ai-task-queue*.json, ai/memory/ai-task-leases*.json, ai/memory/ai-run-journal.jsonl, scripts/ai_mode_cycle.py, scripts/install-ai-mode-scheduler.ps1, .github/workflows/ai-mode-cycle.yml, runtime/tests/test_ai_mode_state.py.
- Verification: python scripts/ai_mode_cycle.py --check PASS; runtime tests pending.
- Safety: no production, secrets, payments or irreversible actions changed.


> **ОБЯЗАТЕЛЬНО каждый 15-минутный цикл:** Telegram-подписки и задания — @Exchange_BotFactoryBot на всех трёх аккаунтах (отписка через 48 ч) и. Подробно: `ai/rules/subscriptions-every-cycle.md`. Без напоминаний Егора.


> **ОБЯЗАТЕЛЬНО каждый 15-минутный цикл:** в конце блока разбор полётов: все задачи и действия, ошибки, где тупил и застрял, что ускорить, правила против повтора, запись в `ai/memory/brain/retro.md` и `mistakes.md`. Подробно: `ai/rules/retro-every-15min.md`.
