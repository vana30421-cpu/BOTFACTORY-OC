"""Deterministic, evidence-backed run retrospectives.

This module records what the runtime can prove. It proposes improvements but
never edits prompts, permissions, policies, or source code automatically.
"""

from __future__ import annotations

import json
import os
import re
import threading
from pathlib import Path
from typing import Any

from ..ids import iso

_LOCK = threading.Lock()
_REDACT = re.compile(
    r"(?i)(bearer\\s+)[A-Za-z0-9._~+/-]+=*|"
    r"((?:api[_-]?key|token|password|secret)\\s*[:=]\\s*)[^\\s,;]+"
)


def _safe(value: str, limit: int = 240) -> str:
    return _REDACT.sub(r"\\1[REDACTED]", value).replace("\\n", " ").strip()[:limit]


class ImprovementJournal:
    """Append one structured retrospective per run to project-local storage."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path).resolve()

    def append_run(self, run: Any) -> dict:
        tasks = list(run.graph) if run.graph is not None else []
        failed = [t for t in tasks if getattr(t.status, "value", "") in {"FAILED", "CANCELLED", "SKIPPED"}]
        reworked = [t for t in tasks if int(getattr(t, "attempts", 0)) > 1]
        verdicts = [r.verdict.value for r in run.reviews]
        candidates: list[dict] = []
        for task in failed:
            candidates.append({"kind": "failure_analysis", "evidence": f"task:{task.id}:{task.status.value}",
                "proposal": "Inspect the recorded task error and add a targeted regression test before retrying."})
        for task in reworked:
            candidates.append({"kind": "rework_reduction", "evidence": f"task:{task.id}:attempts={task.attempts}",
                "proposal": "Review first-attempt findings and improve task inputs or acceptance criteria."})
        if run.errors and not failed:
            candidates.append({"kind": "runtime_error", "evidence": f"run:{run.id}:errors={len(run.errors)}",
                "proposal": "Classify the runtime error and add a deterministic guard or regression test."})
        lesson = ("NO_PROCESS_CHANGE: no failed/cancelled tasks, retries, or run-level errors observed."
                  if not candidates else
                  "REVIEW_REQUIRED: evidence-backed candidates recorded; no automatic policy or code mutation.")
        record = {
            "run_id": run.id, "occurred_at": iso(), "status": run.status.value,
            "request_summary": _safe(str(run.request)), "duration_s": round(run.duration_s, 3),
            "task_count": len(tasks), "failed_task_count": len(failed),
            "reworked_task_count": len(reworked), "review_verdicts": verdicts,
            "error_count": len(run.errors), "errors": [_safe(str(e), 300) for e in run.errors[:10]],
            "candidates": candidates, "lesson": lesson,
            "promotion": "HUMAN_REVIEW_REQUIRED",
        }
        payload = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\\n").encode("utf-8")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with _LOCK:
            fd = os.open(self.path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
            try:
                os.write(fd, payload)
            finally:
                os.close(fd)
        return record
