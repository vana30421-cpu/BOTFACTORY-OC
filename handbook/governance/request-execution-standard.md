# Universal Project Request & Memory Protocol

**Applies to:** every project adopting BOTFACTORY-OC, regardless of language, stack, or repository.
**Purpose:** make every project request resumable, evidence-based, auditable, and progressively improve the operating system.

## 1. Non-negotiable request lifecycle

For every project-related user request, including questions, audits, plans, implementation, and follow-ups:

1. **Identify scope:** resolve the exact repository, project, branch, environment, and request type. Never infer the repository from a stale chat turn.
2. **Refresh repository state:** fetch the current default branch/target branch HEAD, working branch, recent commits, open PRs and relevant CI/deploy state. Build or refresh a repository file inventory. Treat GitHub code/config/tests as implementation truth.
3. **Read the project entrypoint:** read the project's own agent instructions and task/state file first. Then read all mandatory project policies in their declared order. Read the complete mandatory documents, not excerpts.
4. **Read memory:** load the project registry entry, current project memory, active task/checkpoint, relevant decisions, lessons learned, architecture and risk records. Verify their source commit/date; stale memory is a pointer, not proof.
5. **Trace relevant implementation:** inspect every file on the request's actual execution path (entrypoint → router/API → authorization → persistence/provider → output), plus tests/config/migrations. For non-code requests, inspect the relevant authoritative documents/data instead.
6. **Plan and act:** write a concise task brief with objective, scope, acceptance criteria, risk, dependencies and verification. Execute all safe, authorized steps without asking the owner to repeat known instructions.
7. **Verify independently:** review the actual diff; run proportionate targeted, regression, security and integration checks. Record each as PASS, FAIL, NOT RUN or BLOCKED with evidence. A plan, commit, CI, deployment and live E2E are distinct states.
8. **Persist before answering:** update the canonical task tracker/checkpoint; append a request-ledger event for every project-related request; update project memory/decision/architecture/knowledge/lessons only where durable facts changed. If nothing durable changed, record the no-change reason in the request ledger.
9. **Improve the system:** extract one actionable lesson or explicitly record “no process change”; propose/implement a workflow, test, prompt or standard improvement only when supported by evidence. Do not silently rewrite global policy from a single unverified incident.
10. **Close the loop:** read back every changed file from GitHub, verify commit/PR metadata and report only observed outcomes.

## 2. Read-every-time means fresh complete control context, not blind full-repository dumping

Every project-related request MUST refresh the repository inventory and read the complete mandatory instruction set, project state/task checkpoint, registry entry, and applicable memory indexes. It MUST inspect all relevant files and dependencies for that request. A complete byte-for-byte read of every unrelated source file on every conversational turn is not a reliable or efficient guarantee; it wastes context and can reduce accuracy. If a request explicitly asks for a full repository audit, enumerate and inspect the whole repository in bounded batches and report coverage.

No cached HEAD, branch, PR, CI, deployment, provider response, or mutable runtime state may be treated as current without refresh. Immutable file contents may be reused only when the exact commit SHA matches and no intervening change invalidates them.

## 3. Canonical stores and data ownership

| Store | Canonical location | What belongs there |
|---|---|---|
| Project registry | Organization/OS repository: `ai/memory/project-registry.json` | Project ID, repository, default branch, entrypoints, state file, memory paths, environment boundaries |
| Project state | Each project's designated `TASKS.md` or equivalent | Active task, status, scope, acceptance criteria, checkpoints, blockers, next action |
| Project memory | Each project repository, under its declared memory path | Architecture, requirements, product context, validated constraints and durable project facts |
| Decision log | Project or organization decision memory | Append-only decisions, rationale, alternatives, owner/agent, date, superseding decision |
| Request ledger | Project repository, `memory/request-ledger.jsonl` or configured equivalent | One compact event for every project-related request and its disposition |
| Lessons learned | Project memory; promote to company memory only after validation | Incident/experiment outcome, evidence, cause, lesson, preventive action |
| Knowledge base | Organization/OS repository | Reusable concepts and sourced external knowledge, with freshness metadata |
| Metrics | Project-defined metrics store | Lead time, first-pass success, rework, escaped defects, test coverage and outcome metrics |

Do not create a second task tracker when a project already has a canonical one. Register the existing file. If no task tracker exists, scaffold one from the template.

## 4. Request ledger contract

Every project-related user request gets exactly one append-only event, even when it is informational or no code changes are warranted. Minimum fields:

- `event_id`: stable unique identifier;
- `occurred_at`: ISO-8601 UTC timestamp;
- `project_id`, `repository`, `branch`, `head_before`;
- `request_summary`, `request_type`;
- `task_id` or null;
- `context_sources`: paths and exact commit/version references actually read;
- `actions`: files changed, commands/checks run, PR/commit/deployment IDs;
- `verification`: named check + PASS/FAIL/NOT_RUN/BLOCKED + evidence;
- `memory_updates`: paths changed or empty;
- `lesson`: validated lesson or explicit no-change reason;
- `status`: DONE/PARTIAL/BLOCKED/NO_CHANGE.

Never store secrets, access tokens, private keys, payment credentials, raw personal data, or full conversation transcripts. Store a concise task summary, not chat dumps. Apply privacy/retention policy and access controls.

## 5. Task state contract

At intake, create/update the canonical task with ID, objective, owner, scope, non-goals, acceptance criteria, risk, plan, status and start date. After each material step, checkpoint exact branch + commit SHA, changed files, tests and outcomes, blockers, and next action. Resume from the last verified checkpoint. Mark DONE only after acceptance criteria, independent diff review, applicable checks and read-back are complete. Never label unrun checks as passed.

## 6. Memory quality and promotion

- Every durable fact has a source path/URL, source revision/date, confidence, scope, and last-verified timestamp.
- Separate owner-confirmed business facts, observed runtime facts, hypotheses and recommendations.
- Memory is append-only for decisions and lessons; supersede rather than erase. Correct factual errors with a dated correction and source.
- Promote project → organization memory only if reusable across projects and independently validated.
- Record user preferences only when explicitly stated or repeatedly confirmed; never infer sensitive attributes.
- Retrieve only relevant memory, but always read the project memory index and active task state.
- If memory conflicts with current code, config, tests or newer owner instruction, current evidence wins; record the conflict.

## 7. Continuous improvement loop

After every completed or blocked task:
1. Compare expected vs actual outcome.
2. Identify root cause of rework, defect, delay, or success.
3. Record lesson with evidence and affected workflow.
4. Select an improvement: test, checklist, prompt, automation, docs, architecture, or metric.
5. Define expected measurable effect and regression risk.
6. Implement low-risk improvements in a branch; use PR/review for shared policy changes.
7. Measure on subsequent comparable tasks; revert or revise improvements that do not help.

The system does not self-train model weights. “Self-improvement” here means versioned improvements to memory, prompts, tests, workflows, tools and project standards. No agent may modify its own permissions, approval boundaries, production safeguards, or global governance without the required human approval.

## 8. Multi-project operation

Each project has its own CEO/orchestrator context, memory namespace, task tracker, repository and release boundaries. The organization-level registry provides discovery and shared knowledge; project-specific data remains isolated. Cross-project learning is promoted only after validation and must not copy customer secrets or project-private information.

## 9. Safety and approval boundaries

Autonomous execution is allowed within the owner's standing project scope and repository permissions. Human approval remains mandatory for production deployments unless explicitly pre-authorized, irreversible/destructive actions, real financial operations, secret rotation, production data/schema changes, legal commitments, and security-sensitive permission changes. A request to “do everything” does not override these controls.

## 10. Definition of complete

A project request is complete only when:
- fresh context and mandatory policies were read;
- canonical task state and request ledger were updated;
- durable memory was updated or a no-change reason recorded;
- implementation/doc changes were independently reviewed;
- checks and limitations are accurately recorded;
- changed files were read back from GitHub;
- the next step/blocker is explicit;
- the final response matches observed evidence.


## 11. Adaptive Fast Execution (mandatory)

**Objective: reduce elapsed time and unnecessary orchestration without reducing correctness, security, or acceptance criteria.** Speed comes from proportional process, parallel work, focused context, and fewer handoffs—not from skipping necessary verification.

### 11.1 Classify once, then execute

At intake, assign the lowest sufficient tier. Do not run a full planning ceremony before classifying.

| Tier | Typical work | Required execution |
|---|---|---|
| **T0 — Direct** | Explanation, lookup, tiny text/config change, isolated low-risk fix | One capable owner executes directly. No Planner/Decomposer/Coordinator chain and no spawned specialist unless a concrete gap appears. |
| **T1 — Focused** | One bounded feature, bug spanning a few modules, focused audit | One accountable owner; short checklist; add only the specialist or reviewer needed for a specific risk. |
| **T2 — Complex** | Cross-domain feature, architecture change, broad refactor, multi-system workflow | Planner + concise dependency plan; only necessary specialists; parallelize independent work; targeted independent review. |
| **T3 — Critical** | Security-sensitive, destructive, production-data, financial, legal, irreversible or high-impact change | Full risk review, required approvals, independent verification, rollback/recovery plan. Never downgrade to save time. |

If uncertainty affects safety or correctness, choose the higher tier. Otherwise choose the lower tier and escalate only when evidence reveals additional complexity.

### 11.2 Minimum orchestration, not maximum headcount

- The accountable executor may combine CEO/planning/coordinator responsibilities for T0 and T1; do not instantiate separate agents just to reproduce reporting hierarchy.
- Use only agents whose distinct expertise changes the result. A department head is an accountability owner, not an automatic extra execution step.
- Do not create a subtask for work that one specialist can safely complete in one pass.
- Decompose only when there are genuinely independent workstreams, distinct ownership, or dependencies that need scheduling.
- Set a default of one execution pass. Add a second pass only for a concrete blocker, failed check, material ambiguity, or review finding.
- Never ask multiple agents to independently solve the same problem unless an independent comparison is itself required by the risk tier.

### 11.3 Parallelize real independence

- Start independent research, code inspection, tests, and documentation checks concurrently when tools permit.
- Keep dependent steps sequential; do not parallelize writes to the same file or shared mutable state.
- Assign one owner to integrate results and resolve conflicts. Avoid repeated summaries between agents; pass concise findings and exact evidence.
- Stop optional work once acceptance criteria are met. Do not expand scope to fill available capacity.

### 11.4 Proportionate verification preserves quality

- T0: verify the answer/change directly; run a focused check when applicable.
- T1: inspect the diff and run relevant targeted tests plus the most likely regression check.
- T2: run affected tests, relevant regression/security checks, and an independent review of material changes.
- T3: retain all applicable security, QA, approval, rollback, and production verification gates.
- Run the smallest test set that gives reliable evidence first; expand only on failure, risk, or changed scope.
- A check may be marked NOT RUN only with a reason and impact. Never claim a skipped check passed.
- Company-wide quality gates are risk- and deliverable-specific: do not demand UX, performance, legal, security, documentation, or deployment sign-off when that discipline is not affected. Mandatory security/approval gates still apply whenever their trigger conditions are met.
- Do not require deployment or monitoring setup for a documentation-only, advisory, or non-deployable task.

### 11.5 Context and memory efficiency

- Refresh mutable repository state and read the complete mandatory control set as required by section 2. Reuse immutable file contents only when the exact commit SHA matches.
- Read only the implementation path, tests, configuration, and policy sections relevant to the task; do not dump unrelated files or all agent specifications into context.
- Prefer exact file reads, focused line ranges, and concise evidence notes over copying entire repositories into the prompt.
- Keep the request ledger event compact. Batch task-state, ledger, and applicable memory writes at the natural completion checkpoint; do not perform redundant intermediate writes after every trivial action.
- Update durable memory only when a durable fact, decision, constraint, or lesson changed. For no-change requests, record the required compact NO_CHANGE event without manufacturing a lesson or policy proposal.
- Continuous improvement is evidence-led, not a mandatory essay: record a concise no-change reason when no actionable lesson exists.

### 11.6 Completion and response

- Preserve all acceptance criteria. “Fast” never means incomplete, untested, insecure, or falsely marked done.
- Report only the material result, changed files, checks with status, and blocker/next step. Use the short owner-facing format by default; expand only when complexity or the user requests it.
- Track elapsed time, handoffs, rework, first-pass success, and escaped defects by tier. Optimize for lower lead time **without increasing rework or escaped defects**.
