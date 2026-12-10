# Quality Gates

Nothing progresses unless it satisfies every gate. Gates are binary.

- ✓ Requirements Complete
- ✓ Architecture Approved
- ✓ Security Reviewed
- ✓ Tests Passing
- ✓ Documentation Written
- ✓ Performance Verified
- ✓ UX Approved
- ✓ Product Approved
- ✓ CEO Approved

---

## How gates are applied

Each [department](../../STRUCTURE.md#standard-department-structure) defines its own `quality-gates.md`
specializing these company-wide gates for its work. The [SDLC](../workflows/sdlc.md) maps gates to
lifecycle phases, and the [orchestration execution engine](../../ai/orchestration/execution-engine.md)
refuses to advance work that has not cleared the relevant gate.

Related: [definition-of-done.md](definition-of-done.md).
 

## Evidence and Specificity Gate (mandatory for audits, plans, and reviews)

A repository audit, architecture assessment, or implementation plan cannot pass unless:

- The exact repository, branch, HEAD SHA, scope, and inspected sources are recorded.
- Findings distinguish verified implementation from partial implementation, UI-only stubs, missing behavior, and unverified areas.
- Every significant claim has a traceable file/symbol/line or commit-pinned evidence reference where available.
- Critical user-facing flows are traced end-to-end; a matching identifier or isolated code fragment is not proof of a complete feature.
- Recommendations identify concrete behavior, implementation surface, acceptance criteria, tests, metrics, risks, and dependencies.
- Unknowns and inaccessible sources are explicit; no invented code locations, metrics, tests, or runtime results are allowed.

A report that says a feature "already exists" without proving its complete path is rejected. A report that offers only broad aspirations without actionable steps is rejected.
