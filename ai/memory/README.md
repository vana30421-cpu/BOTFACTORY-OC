# Memory

Memory is the persistent, structured knowledge that lets Company OS improve over time instead of
relearning everything each session. The [Memory Manager](../orchestration/memory-manager.md) and
[Knowledge Manager](../orchestration/knowledge-manager.md) own reads and writes; memory is **never
modified without validation**.

## Memory types

| Store | Scope | File |
|---|---|---|
| Session | Current conversation only | [session-memory.md](session-memory.md) |
| Project | One project's architecture, requirements, decisions | [project-memory.md](project-memory.md) |
| Company | Standards, principles, conventions, policies | [company-memory.md](company-memory.md) |
| Department | A department's operating knowledge | [department-memory.md](department-memory.md) |
| User | Preferences, goals, constraints, prior work | [user-memory.md](user-memory.md) |
| Customer | Customer context and history | [customer-memory.md](customer-memory.md) |
| Research | Findings, benchmarks, sources | [research-memory.md](research-memory.md) |
| Architecture | System designs and their rationale | [architecture-memory.md](architecture-memory.md) |
| Decision | Decisions and why they were made | [decision-memory.md](decision-memory.md) |
| Meeting | Meeting decisions and action items | [meeting-memory.md](meeting-memory.md) |
| Documentation | Canonical docs index | [documentation-memory.md](documentation-memory.md) |
| Lessons Learned | What worked, what failed | [lessons-learned.md](lessons-learned.md) |
| Prompt | Reusable, versioned prompts | [prompt-memory.md](prompt-memory.md) |
| Knowledge Base | Concepts, algorithms, references | [knowledge-base.md](knowledge-base.md) |

## Cross-cutting mechanics

| Concern | File |
|---|---|
| How context is assembled and bounded | [context-management.md](context-management.md) |
| How memory is retrieved | [retrieval.md](retrieval.md) |
| Updates, retention, and versioning | [retention-and-versioning.md](retention-and-versioning.md) |

## Principles

- **Validated writes only** — no hallucinated memory; every fact has a source and timestamp.
- **Right memory, right scope** — session facts never leak into company memory without promotion.
- **Retrievable** — everything is tagged for [retrieval](retrieval.md).
- **Versioned** — memory changes are traceable and reversible.


## Project-wide operational memory
- [Project context cache](project-context-cache.md): per-request freshness, incremental indexing, source revisions and conflict handling.
- [AI task queue](ai-task-queue.json): shared queue for interactive and autonomous tasks.
- [AI task leases](ai-task-leases.json): active leases and conflict prevention.
- [AI run journal](ai-run-journal.jsonl): append-only cycle and lesson records.
 (mandatory)

- [Project registry](project-registry.json): cross-project index, repository entrypoints, task trackers and environment boundaries.
- [Project memory template](project-memory-template.md): bootstrap for isolated project memory.
- [Request ledger](request-ledger.jsonl): append-only events for project-related requests handled by this OS runtime.
- [Request ledger schema](request-ledger.schema.json): audit event shape for repository-level request tracking.
- [Universal request protocol](../../handbook/governance/request-execution-standard.md): mandatory read/execute/verify/persist/improve lifecycle.

- Runtime retrospectives are stored in the configured trace directory as `improvement-journal.jsonl`; candidate changes require independent review before promotion.
