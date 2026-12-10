# Project Context Cache and Freshness Policy

## Source of truth
GitHub files and runtime state are authoritative. Cached summaries are navigation aids, never evidence of current implementation.

## Per-request refresh (mandatory)
1. Fetch current default/target branch HEAD and working branch HEAD.
2. Refresh task tracker, project registry entry, mandatory instruction files and memory indexes.
3. Refresh mutable PR, CI, release and deployment state relevant to the request.
4. Resolve changed files since the last verified SHA. Read all request-relevant changed files and their execution dependencies.
5. Rebuild only affected memory chunks; retain unchanged chunks only when their source blob SHA is identical.
6. Mark unresolved references STALE and exclude them from factual claims until revalidated.

## Memory record metadata
Each durable record should carry: project_id, scope, source_path, source_revision, source_date, observed_at, last_verified_at, confidence, fact_type (owner-confirmed/observed/hypothesis/recommendation), and supersedes (optional).

## Conflict and expiry
- Newer source evidence supersedes older cache entries.
- Current code/config/tests override an outdated prose summary.
- Owner-confirmed business facts remain owner-confirmed until the owner updates them; runtime health claims still require fresh telemetry.
- Time-sensitive external research receives a review date and is not treated as timeless project memory.
- Never delete historical decisions; append a correction or superseding decision.

## Efficiency
Do not reread every unrelated source file on every request. Always refresh the complete control plane and project inventory; read the full execution path for the requested task. Full-repository audits require bounded, explicit coverage reporting.
