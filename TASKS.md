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

## Active task: Universal project memory and request lifecycle
- ID: `universal-memory-20261210`
- Status: IN_PROGRESS / PR OPEN / TESTS NOT RUN
- Branch: `feat/universal-project-memory-runtime-20261210`
- PR #1: https://github.com/vana30421-cpu/BOTFACTORY-OC/pull/1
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
- Verification: GitHub read-back PASS; runtime tests NOT RUN; CI NOT RUN; merge NOT VERIFIED.
- Safety: no production deployments, destructive actions, secrets, or external provider calls.
- Next: run `python runtime/run_tests.py`, inspect CI and PR diff, fix any failures, then update this file with evidence. Do not mark DONE until checks pass and PR is merged or owner accepts it.


### Final ledger verification checkpoint — 2026-12-10
- Request-ledger event read-back: PASS; source evidence and separate runtime-test NOT RUN status recorded.
- Latest request-ledger commit: `e17c31f534d316a9462d7c65406af91d8484f65a`; latest branch comparison: 21 ahead / 0 behind main.
- PR #1 remains OPEN / NOT MERGED. Runtime tests and CI remain NOT RUN; do not mark DONE.


## MARS-inspired deterministic runtime + Kaizen — 2026-12-10
- Status: IMPLEMENTED ON FEATURE BRANCH / PR #1 OPEN / RUNTIME CI PENDING.
- Added MARS-inspired workbench, Goal Keeper, project context cache/freshness policies and populated BOTFACTORY-OC project memory.
- Runtime now refreshes file-backed memory from disk before each request; stale removed/renamed memory chunks are cleared from the retrieval index.
- Added persistent `improvement-journal.jsonl` per runtime run: records outcomes, failed tasks, rework, review verdicts, sanitized errors and preventive candidates; no automatic policy/source mutation.
- Request ledger now records review verdicts and improvement candidate count.
- Added tests for memory refresh and retrospective persistence/redaction; added PR-triggered Python 3.12 runtime test workflow.
- Multi-model arena is optional/configurable; no default paid LLM calls. No model-weight self-training. Shared memory promotion remains policy-gated.
- Checks: GitHub read-back pending; runtime test suite/CI pending; PR is not merged; no deployment.

- Final verification: runtime CI PASS (229 tests) and Docs check PASS on commit `a9d34dc1747c82bd484ba182dd053a7d43b9f50f`; final docs-only head `0636201ba62e788e3ba05d10184d0dddaf5d1e4e` read back. PR #1 mergeable=true, still open at checkpoint.
- Independent review: runtime refresh is per request; improvement journal is append-only and redacts common credential patterns; memory promotion remains gated; Windows absolute path test fixed cross-platform; no production deployment.

### Merge checkpoint — 2026-12-10
- Status: MERGED TO MAIN / RUNTIME CI PASS / DOCS CI PASS.
- PR #1 merged via squash; merge commit: `ec5f4ab69ceaba51ad247309d68b2609adc55641`.
- Runtime suite: 229 tests PASS on final pre-merge source commit `a9d34dc1747c82bd484ba182dd053a7d43b9f50f`.
- Docs check: PASS (internal links, structure, authoring conventions) on `0636201ba62e788e3ba05d10184d0dddaf5d1e4e`.
- No production deployment. Runtime improvements are available in main; external ChatGPT requests still require the active agent to execute the repository persistence protocol.
