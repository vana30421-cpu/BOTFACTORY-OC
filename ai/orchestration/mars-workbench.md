# MARS-Inspired Project Workbench

**Purpose:** prepare a reliable engineering workshop before asking an LLM to change a project. This is an original implementation inspired by the public MARS workflow description and the owner's screenshots; it is not the private MARS source code.

## 1. Workshop before work (harness + scaffolding)

The system must verify these resources before execution:
1. **Project identity:** repository, default branch, active branch, project CEO, canonical task tracker, isolated memory namespace.
2. **Workshop:** source tree inventory, architecture/entrypoint map, build/test commands, dependency manifests, migrations, CI workflows, coding standards and runbooks.
3. **Tools and materials:** GitHub read/write scopes, local/remote execution environment, test fixtures, staging resources, observability and rollback path.
4. **People/roles:** accountable orchestrator, planner, implementer, independent reviewer, QA, security reviewer and Goal Keeper.
5. **Safety stock:** known-good commit, feature branch, test data, backups where applicable, rate limits, budgets and recovery instructions.
6. **Rules:** allowed/denied actions, production boundary, approval gates, secret handling and definition of done.

If a required workshop item is missing, record a BLOCKER and do not improvise credentials, environments or destructive permissions.

## 2. Deterministic request state machine

```
REQUESTED
  -> PROJECT_RESOLVED
  -> REPOSITORY_REFRESHED
  -> CONTEXT_LOADED
  -> TASK_SPECIFIED
  -> PLAN_APPROVED_BY_POLICY
  -> EXECUTING
  -> TESTING
  -> INDEPENDENT_REVIEW
  -> PERSISTING
  -> RETROSPECTIVE
  -> DONE | PARTIAL | BLOCKED | FAILED
```

A transition is allowed only when its exit gate is satisfied. No agent may skip a state. Every state writes a timestamped trace with request ID, project ID, branch and evidence.

### Transition gates
- **PROJECT_RESOLVED:** exact repo/project/branch identified from registry and current request.
- **REPOSITORY_REFRESHED:** fresh HEAD, file inventory, PR/CI/deploy state, no unverified cached state.
- **CONTEXT_LOADED:** complete mandatory rules, task checkpoint, project memory index and relevant source dependencies read.
- **TASK_SPECIFIED:** objective, scope, non-goals, acceptance criteria, risk and rollback path explicit.
- **EXECUTING:** isolated feature branch; permitted tools only; bounded retries/time/budget.
- **TESTING:** targeted tests plus regression/security checks selected by risk.
- **INDEPENDENT_REVIEW:** reviewer did not author the change; checks diff against task and invariants.
- **PERSISTING:** task, ledger, memory and decision records updated; writes read back.
- **RETROSPECTIVE:** compare expected/actual, record evidence-backed lesson or no-change reason.
- **DONE:** all acceptance criteria and applicable gates pass. Otherwise report PARTIAL/BLOCKED/FAILED.


## 2A. Workflow shown in the owner's MARS screenshots

### New project
1. Capture the idea, user, problem and measurable goal.
2. Select the configured LLM/provider through the workbench.
3. Create an isolated project folder and initialize its project memory.
4. Create/link the GitHub repository and establish the default branch.
5. Work only inside that project's folder and memory namespace.
6. Commit and push a known-good checkpoint.

### Existing project
1. Select the project and configured LLM/provider.
2. Open the existing project folder.
3. Pull the latest GitHub changes.
4. Read the project's context, task checkpoint and applicable memory.
5. Continue from the last verified checkpoint.
6. Commit and push the verified changes.

The screenshot also depicts any-device access, a central MARS work interface, selectable LLMs, per-project independent memory and GitHub synchronization. These are architecture requirements, not proof that the original MARS source code is publicly downloadable.

## 3. Agent roster and accountability

| Role | Responsibility | Must not do |
|---|---|---|
| Project CEO / Orchestrator | Own outcome, route work, resolve cross-domain conflicts | Change owner intent or bypass gates |
| Planner | Convert request to bounded plan and acceptance criteria | Edit production |
| Task Decomposer | Build dependency DAG with atomic tasks | Invent scope |
| Implementer | Change assigned files only | Self-approve own work |
| QA Engineer | Tests, boundary cases, regression and reproducibility | Mark unrun checks PASS |
| Security Reviewer | Threat model, permissions, secrets, data boundaries | Read secret values unnecessarily |
| Independent Reviewer | Challenge assumptions, inspect diff and evidence | Rubber-stamp implementer |
| Memory Keeper | Retrieve, validate, version and persist durable context | Promote unsupported claims |
| Goal Keeper | Detect scope drift, missing gates, false completion claims | Rewrite requirements unilaterally |

One agent may hold multiple roles on small tasks, but implementation and final review must remain logically independent; high-risk work requires a separate reviewer.

## 4. Optional MARS Arena (multi-model cross-examination)

Use an arena only when impact, uncertainty or irreversibility justifies the extra cost:
- **Proposer:** presents the best solution and evidence.
- **Prosecutor:** searches for failure modes, contradictions and hidden assumptions.
- **Defender:** tests whether criticism is supported and proposes mitigations.
- **Judge/Synthesizer:** compares arguments against acceptance criteria and source evidence; lists unresolved disagreements for the owner.

Models/providers are configurable adapters. The default must not make paid external calls or require multiple API keys. If only one LLM is available, simulate role-separated reviews as separate prompts/tasks and disclose that this is not independent model consensus. Human decision remains final for one-way-door decisions.

## 5. Memory architecture

- **Registry:** maps project ID to repo, entrypoint, rules, task tracker, memory roots and environment boundaries.
- **Project memory:** stable architecture, invariants, user/customer context, verified operational facts.
- **Task state:** current objective, status, acceptance criteria, checkpoints and blockers.
- **Decision memory:** append-only decision, alternatives, rationale, evidence and superseding decision.
- **Lessons learned:** defect/rework cause, evidence, preventive action and outcome metric.
- **Request ledger:** one compact event per request; no full chat dumps or secrets.
- **Knowledge base:** reusable, sourced knowledge with publication date and review date.
- **Metrics:** first-pass acceptance, rework rate, escaped defects, lead time, test reliability and business outcome.

Memory is project-isolated by default. Cross-project promotion requires independent validation and removal of project-private details.

## 6. Freshness and incremental context

At every request, refresh mutable GitHub/runtime state and reload the project memory index from its source files. Reuse an immutable source snapshot only when its exact commit SHA matches. Store source path, blob/commit SHA, observed date, confidence, scope and last-verified time for durable facts. A scheduled audit should flag broken paths, stale references and conflicting facts; it must not silently overwrite them.

## 7. Kaizen feedback loop

After every request, including blocked/no-change:
1. Compare expected outcome with actual outcome.
2. Read reviewer findings, failed checks, retries, escaped defects and user correction.
3. Classify root cause: context gap, requirement ambiguity, wrong agent, weak test, tool failure, stale memory, architecture flaw or external dependency.
4. Record a concise, source-backed retrospective.
5. Propose the smallest preventive improvement: regression test, task template, retrieval rule, prompt, workflow, metric or tool.
6. Apply low-risk improvements in a feature branch; shared rules and architecture require independent review.
7. Measure the next comparable requests; revert improvements that increase errors, rework, latency or cost.

The system improves its versioned operating artifacts, not the underlying LLM weights. Never convert one unverified user correction into a universal rule.

## 8. Creator-specific application

For BOTFACTORY Creator, this workbench is an engineering workflow, not a new end-user bot feature. Preserve existing Creator flows and validated revenue integrations. Use fresh code evidence and isolated staging for changes. No production Worker, production D1, real payment or secret mutation without separate explicit approval.
