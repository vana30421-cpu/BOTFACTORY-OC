# Execution Lifecycle

The states every unit of work moves through, and the rules for delegation, conflict resolution, and
retries.

## States

```
REQUESTED → CONTEXT_REFRESHED → ASSIGNED → IN_PROGRESS → IN_REVIEW → PERSISTED → AWAITING_APPROVAL → EXECUTING → VERIFIED → DONE
                          │             │              │              │
                          └─ BLOCKED ◄──┴──────────────┴──────────────┘
                          └─ FAILED → (retry) → ASSIGNED
```

## Mandatory context and persistence gates

- No project task enters IN_PROGRESS until repository HEAD/inventory, mandatory instructions, canonical task state and relevant project memory have been refreshed.
- No task enters DONE until the request ledger, canonical task tracker and applicable memory stores have been updated and read back.
- Informational project requests also receive a ledger event; use NO_CHANGE with a reason when no durable memory/task change is justified.
- If a connector/runtime cannot write a required store, mark PERSISTENCE BLOCKED; never imply that the memory was updated.

## Delegation

Work is delegated top-down: [CEO Agent](ceo-agent.md) → [Planner](planner.md) →
[Task Decomposer](task-decomposer.md) → [Coordinator](coordinator.md) → specialist agents. Each level
delegates the *what*, and the level below owns the *how*.

## Conflict resolution

When two agents disagree or produce incompatible outputs:

1. Compare against acceptance criteria and [standards](../../handbook/standards/) — the objective rule wins.
2. If still tied, the owning executive agent decides.
3. If cross-domain, the [CEO Agent](ceo-agent.md) decides, recording rationale to [decision memory](../memory/decision-memory.md).

## Retry logic

- **Transient failure** (tool/timeout): retry with backoff, up to a bounded limit.
- **Deterministic failure** (wrong output): return to the author with the [Reviewer](reviewer.md) findings; do not blind-retry.
- **Repeated failure**: escalate to the CEO Agent; consider re-planning.
- **Post-execution failure**: trigger [rollback](../../handbook/departments/post-launch/rollback.md) and an [incident report](../../handbook/templates/documents/incident-report.md).

## Idempotency & safety

Irreversible actions run only after recorded [approval](approval-engine.md) and are designed to be
safely re-runnable or explicitly guarded against double-execution.


## Adaptive lifecycle by risk tier

Apply the [Adaptive Fast Execution policy](../../handbook/governance/request-execution-standard.md#11-adaptive-fast-execution-mandatory).

- T0/T1 may transition directly from context refresh to assignment/in-progress under one accountable owner; separate Planner, Decomposer, Coordinator, and reviewer instances are not mandatory.
- T2 uses only the planning/decomposition/review stages needed by its actual dependencies and risks.
- T3 retains full applicable review and approval stages.
- Do not create artificial state transitions or agent handoffs when the same authorized owner can perform them safely.
- Keep the mandatory context refresh, truthful verification, task checkpoint, request ledger, and approval boundaries intact.
- Default to one pass; retry or revise only against a specific failure, timeout, or actionable review finding. Stop after acceptance criteria are met.
