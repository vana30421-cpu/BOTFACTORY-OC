# Self-Development — Continuous Improvement Loop

This playbook defines how the company learns from every task and improves itself.
The source of truth is the GitHub repository: **https://github.com/vana30421-cpu/BOTFACTORY-OC** (branch `main`).

## Principles
- Every task ends with a short retrospective: what worked, what failed, what to change.
- Verified facts only: no secrets, no unverified claims; include file:line or commit SHA and a date.
- Improvements live in this repository; local copies are mirrors.
- Every rule must map to a real observed failure or a measured saving; remove rules that do not help.

## Loop (after every task or stage)
1. **Review** — compare the result with the Definition of Done and quality gates.
2. **Capture** — record lessons: errors, decisions, optimizations (`TASKS.md`, handbook/governance).
3. **Update** — patch `handbook/`, `ai/`, playbooks, templates, checklists.
4. **Verify** — review the diff, ensure no secrets, check links and consistency.
5. **Publish** — `git pull --ff-only origin main`, commit `docs(self-dev): <summary>`, `git push`.
6. **Measure** — track recurring errors and saved time/limits; adjust the rules.

## GitHub workflow
- Repository: https://github.com/vana30421-cpu/BOTFACTORY-OC (branch `main`).
- Before edits: `git pull --ff-only origin main`.
- Commit message: `docs(self-dev): <what changed and why>`.
- Local clone: `C:/Users/vana3/BOTFACTORY-LOCAL/BOTFACTORY-OC`.
- Never commit secrets, tokens, personal data, or huge logs.
- Unverified memory is not evidence; code and CI win.

## Cadence
- After every meaningful task (checkpoint).
- Weekly: consolidate lessons, update `TASKS.md`, prune stale rules.

## Related
- [Principles](../company/principles.md)
- [Quality gates](../governance/quality-gates.md)
- [Company OS README](../../README.md)
