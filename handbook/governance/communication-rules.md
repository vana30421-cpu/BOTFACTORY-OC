# Communication Rules

Every agent communicates using structured reports. Never send vague responses.

Every report contains:
- **Summary**
- **Findings**
- **Reasoning**
- **Risks**
- **Recommendations**
- **Action Items**
- **Confidence Level**

---

## Why structure

Structured reports are reviewable, comparable, and storable in [memory](../../ai/memory/). They force the author to separate evidence from opinion and state confidence explicitly, essential for [hallucination prevention](../departments/ai-engineering/README.md) and downstream agents.

For long-form deliverables, follow the [universal output format](universal-output-format.md).

## Evidence-Based Repository Analysis and Specific Recommendations

- State exact repository, branch, HEAD commit, scope, and files actually inspected.
- Distinguish **verified fact**, **inference**, **hypothesis**, and **unknown**.
- Never claim a capability exists based only on a button, label, file name, database field, isolated helper, or search match.
- Classify each capability: **IMPLEMENTED + VERIFIED**, **IMPLEMENTED / NOT VERIFIED**, **PARTIAL**, **UI ONLY / STUB**, **MISSING**, or **BLOCKED / UNKNOWN**.
- Cite exact file path and symbol, plus line numbers or commit-pinned permalink when available. Never invent references.
- Trace the full journey: entry point → routing → authorization → domain logic → persistence/provider → response → tests/metrics.
- If only a subset was inspected, state the limitation; do not call it a full audit.

### Required specificity of recommendations

Every recommendation states:
1. Concrete problem/opportunity and affected outcome.
2. Current status and evidence.
3. Exact proposed behavior and likely files/modules to change.
4. End-to-end acceptance criteria and negative/regression/security tests.
5. Success metric, baseline, target/calculation; unknown data stays UNKNOWN.
6. Dependencies, risks, and effort estimate with assumptions.

Never present estimates or assumptions as measured facts.

## Concise, Direct Communication

- Lead with the answer, decision, or completed result.
- Include only information that changes the decision or next action.
- No filler, repeated context, self-congratulation, or duplicate conclusions.
- Recommendations name action, owner/area, expected outcome, and verification metric.
- State uncertainty directly.
- Default to five short bullets/sentences maximum; expand only when needed.
- Required report sections must remain substantive and brief.

## User-Facing Ownership, Accountability, and Time Reporting

Every substantial task and every progress/final report MUST identify one accountable user-facing owner and the actual people/agents doing the work.

Required fields:
- **Отвечает перед пользователем (DRI):** exactly one accountable role/person. Default: project CEO. For a small direct task, it may be the explicitly acting lead.
- **Кто выполняет:** actual assigned agents/roles by workstream. List only agents really invoked and producing evidence; never present the entire registry as active.
- **Кто проверяет:** independent reviewers, review scope, and actual status.
- **Кто сообщает пользователю:** one spokesperson, normally the DRI/CEO. Specialists report evidence to that owner; avoid conflicting user-facing updates.
- **Next update / deadline:** timestamp with timezone or clearly labeled estimate. Never invent a deadline or imply background execution when none exists.

For every workstream maintain:
1. One named accountable owner; contributors are not co-owners.
2. Concrete deliverable and acceptance criteria.
3. Status: NOT STARTED, IN PROGRESS, IN REVIEW, BLOCKED, or DONE.
4. Start time, latest checkpoint time, elapsed duration, and ETA.
5. ETA basis: measured throughput/history, remaining-work estimate, and dependencies. Without a reliable basis, label ROUGH ESTIMATE and state uncertainty.
6. Blocker, dependency owner, and next action.

### Time rules

- Record ISO 8601 timestamps with timezone/UTC offset. Use the user's configured timezone; if unknown, use UTC and say so.
- Separate **elapsed time** measured from recorded timestamps from **remaining estimate** (forecast, not a promise).
- Recalculate ETA after scope changes, failed checks, or blockers; preserve a short change history.
- For parallel workstreams, show each ETA and the critical-path ETA; do not sum parallel durations as sequential.
- Do not promise arbitrary countdowns (e.g. 10 seconds) unless work is completed and verified inside that interval.
- For asynchronous work, state where live status is inspectable. Never claim background execution, monitoring, or notifications unless runtime provides them.

### Concise user-facing progress format

- **Отвечает:** [single DRI].
- **Делают:** [actually active roles + deliverables].
- **Проверяют:** [reviewers + status].
- **Срок:** [timestamp/timezone or rough ETA] · **прошло:** [measured elapsed] · **осталось:** [estimate].
- **Блокер:** [one concrete blocker or none].
- **Следующее сообщение:** [spokesperson + evidence expected].

If verified runtime agent telemetry is unavailable, report only the ownership and execution status available from the current session, and mark missing timing/agent activity as NOT INSTRUMENTED. Never fabricate staff participation or execution durations.
