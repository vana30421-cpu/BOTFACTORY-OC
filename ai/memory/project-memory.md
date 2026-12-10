# Project Memory

**Scope:** a single project, across sessions.

## What's stored
Architecture · requirements · roadmap · tasks · design decisions · open risks — the durable state a project needs to be resumed by any agent.

## Lifetime
Lives for the life of the project; archived at [end-of-life](../../handbook/departments/post-launch/end-of-life.md).

## Writers / readers
Written by project agents via the [Memory Manager](../orchestration/memory-manager.md); read at task start to assemble context.

## Links
Architectural rationale → [architecture-memory.md](architecture-memory.md); decisions → [decision-memory.md](decision-memory.md).


---

## Active project instance: BOTFACTORY-OC

- Project ID: `botfactory-os`
- Repository: https://github.com/vana30421-cpu/BOTFACTORY-OC
- Default branch: `main`
- Entry point: `README.md`
- Canonical task tracker: `TASKS.md`
- Universal request protocol: `handbook/governance/request-execution-standard.md`
- MARS-inspired workbench: `ai/orchestration/mars-workbench.md`
- Runtime: `runtime/companyos/`
- Request ledger: `ai/memory/request-ledger.jsonl`

### Mission
Provide a deterministic, project-isolated operating system for AI-assisted work: prepare the engineering workshop, resolve objectives into bounded tasks, execute through gated states, independently verify, persist useful context and improve the operating process from evidence.

### Architecture and invariants
- Markdown agent/governance specs are the operating contract; Python runtime in `runtime/companyos/` executes orchestration.
- Runtime includes planner, task decomposer, agent selector/spawner, DAG scheduler, aggregator, reviewer and synthesizer.
- File-memory retrieval indexes `ai/memory/*.md`; the retrieval index is refreshed from disk at the beginning of each runtime request.
- Agent memory writes are proposals by default. Persistent promotion is policy-gated.
- Each runtime execution writes a request-ledger event and an improvement retrospective when enabled.
- Improvement journal records observed failures/rework and preventive candidates; it does not self-edit shared policies or source code.
- Multi-provider LLM arena is optional; no default paid provider calls or model-weight self-training.
- Production, destructive and irreversible actions retain explicit approval gates.

### Validated requirements
- Each project has its own CEO/orchestrator context, memory namespace and task tracker.
- AI challenges a proposed approach when evidence supports a better one; it does not agree automatically or silently change the owner's objective.
- Indexed, source-versioned memory reduces repeated context analysis while mutable state is refreshed each request.
- Every project request should be resumable, auditable and feed a measurable Kaizen loop.

### Lessons
- A prompt-only promise does not create persistence: runtime writes, task checkpoints and read-back are required.
- A runtime execution ledger does not automatically capture requests handled by an external ChatGPT session; connector-level writes require an active agent with repository write access.
- Self-improvement must be evidence-based and versioned. Automatic mutation of shared policy from one unverified incident creates regression risk.

### Freshness
Revalidate branch, PR, CI, runtime and deployment state on every request. Source code and tests override this summary when they conflict.


### BOTFACTORY AI CEO adaptation — 2026-12-10
- Owner-approved direction: financial growth targets of +15% minimum, +30% target, +50% ambitious month-over-month; focus levers are Customer Growth, Revenue per Customer, Cash Reserve, and New Revenue Streams.
- Strategic outcomes: operational independence, opportunity discovery, resilience, corporate culture, and continuous improvement.
- PR #4 adds the growth charter, expanded CEO mandate, always-on Cloudflare runtime architecture, and founder setup guide for Workers AI Free + Gemini API Free.
- Current reality at inspection: Python CompanyOS runtime remains request-oriented; no dedicated autonomous CEO Worker or Cloudflare Queues were found in the connected account. No runtime deployment or provider setup has occurred.
- Safety: preserve BOTFACTORY Creator production/staging boundaries; never send sensitive customer or production data to Gemini Free because Google may use free-tier content to improve products.
