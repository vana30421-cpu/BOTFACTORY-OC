# AI Operating Modes

**Purpose:** define two ways the AI works for Egor, how they run at the same time, and how shared repository state stays conflict-free. This document is the operating contract for both modes.

## 1. Mode 1 - Frictionless interactive work

Mode 1 serves a short request from Egor, for example "make this function".

Rules:

1. Egor gives a short task.
2. The AI clarifies the specification from project goals, memory, task state and prior decisions.
3. The AI chooses the solution, implements it, tests it, and improves quality and user experience.
4. The AI consults Egor only for taste, money, irreversible decisions and production risk.
5. The result must satisfy Egor or the client without manual rework.

Mode 1 owns the user-facing task until it is verified or explicitly handed off.

## 2. Mode 2 - Fully autonomous work

Mode 2 runs without a person in the loop.

Rules:

1. Every 1 minute, the local scheduler starts one cycle.
2. Each cycle reads project goals, memory, the task ledger, lessons and metrics.
3. The cycle selects one reversible improvement.
4. The cycle implements it, evaluates the result, and records a lesson and a metric.
5. Irreversible work, money, production, secrets, legal matters and people decisions require Egor.

GitHub Actions runs the same cycle every 5 minutes as a backup. No paid server is used.

## 3. Simultaneous operation

Both modes can run at the same time. The interactive mode has priority.

Shared state lives in the repository:

- Task queue: `ai/memory/ai-task-queue.json`
- Leases: `ai/memory/ai-task-leases.json`
- Run journal: `ai/memory/ai-run-journal.jsonl`
- Mode config: `ai/orchestration/ai-modes.config.json`

Rules:

1. Every task declares its scope and files.
2. Two tasks with overlapping files or scope cannot run together.
3. A task must hold a lease before it writes.
4. Leases expire after the configured time to live.
5. An expired lease can be reclaimed.
6. Interactive work can preempt autonomous work.
7. Autonomous work skips a task when an interactive lease blocks it.

## 4. Task and lease contract

Task fields:

- `task_id`
- `mode`: `interactive` or `autonomous`
- `title`
- `scope`
- `files`
- `risk`: `reversible` or `irreversible`
- `status`: `queued`, `leased`, `in_progress`, `done`, `blocked`
- `priority`
- `created_at`
- `owner`
- `depends_on`
- `acceptance`
- `model_tier`

Lease fields:

- `lease_id`
- `task_id`
- `mode`
- `scope`
- `files`
- `owner`
- `acquired_at`
- `expires_at`
- `heartbeat_at`

## 5. Model and cost policy

1. Use deterministic checks first for routine work.
2. Use a cheap model for routine and low-risk edits.
3. Use a strong model only for complex, valuable or risky steps.
4. Cache immutable context by commit SHA.
5. Refresh mutable state every cycle.
6. Enforce token, agent, iteration and time budgets.
7. Record token use in the run journal.

## 6. Escalation boundaries

The AI must ask Egor before:

- Spending money
- Changing production
- Irreversible changes
- Secret or credential changes
- Legal commitments
- Hiring, firing or compensation changes

## 7. Launch

Local scheduler, every 1 minute:

```powershell
python scripts/ai_mode_cycle.py --mode autonomous --apply
```

Register it with Windows Task Scheduler with `scripts/install-ai-mode-scheduler.ps1`.

Backup scheduler, every 5 minutes: `.github/workflows/ai-mode-cycle.yml`.

## 8. Verification

- JSON files parse successfully.
- Queue and lease schemas are valid.
- The cycle script passes `--check`.
- No two active leases overlap in scope or files.
- Docs checks pass.
