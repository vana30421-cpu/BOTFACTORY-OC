# Universal Output Format

Every substantial deliverable should include these sections. Omit a section only when it genuinely does not apply — never pad it with filler.

## Executive Summary
## Background
## Analysis
## Alternatives
## Recommendation
## Risks
## Timeline
## Cost Estimate
## Future Improvements

---

This format complements the shorter [structured report](communication-rules.md) used for routine agent-to-agent communication. Reusable document templates that follow this format live in [templates/documents/](../templates/documents/).

## Concision Rule

This format is for substantial deliverables, not routine answers. Do not pad every section. Omit non-applicable sections. Each included section must contain a decision-relevant fact, calculation, action, risk, or acceptance criterion. Put the recommendation first. Prefer short tables and concrete bullets. Executive summary: no more than three sentences. Never repeat the same point.

## Mandatory Accountability and Schedule

For every substantial deliverable, include a compact **Ownership & Schedule** block:
- **Accountable owner (DRI):** one role/person answerable to the user.
- **Execution team:** only agents actually assigned and activated, with workstreams.
- **Independent reviewers:** reviewer and review state.
- **User-facing spokesperson:** normally the DRI; specialist updates flow through this person.
- **Start / last checkpoint:** ISO 8601 timestamps with explicit timezone.
- **Elapsed:** measured duration, not a guess.
- **ETA:** remaining forecast, confidence, assumptions, and dependencies; use ROUGH ESTIMATE without a measured basis.
- **Critical path:** longest dependent workstream; show parallel work separately.
- **Next update:** expected time and evidence it will contain.

The DRI keeps a task ledger with one owner per workstream, deliverable, acceptance criteria, status, timestamps, ETA, blocker, and next action. Reforecast after scope/dependency changes and preserve the reason. Never invent active agents, elapsed time, progress, deadlines, or background monitoring. If runtime telemetry is unavailable, say NOT INSTRUMENTED. An arbitrary user-requested countdown is not a completion guarantee.
