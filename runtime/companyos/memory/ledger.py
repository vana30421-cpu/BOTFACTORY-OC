"""Append-only, privacy-conscious execution ledger for runtime requests."""

from __future__ import annotations

import json
import os
import re
import threading
from pathlib import Path
from typing import Any

from ..ids import iso, new_id

_REDACT = re.compile(
    r"(?i)(bearer\s+)[A-Za-z0-9._~+/-]+=*|"
    r"((?:api[_-]?key|token|password|secret)\s*[:=]\s*)[^\s,;]+"
)
_LOCK = threading.Lock()


def _safe_summary(value: str, limit: int = 240) -> str:
    """Keep a short request label; redact common credential patterns."""
    return _REDACT.sub(r"\1[REDACTED]", value).replace("\n", " ").strip()[:limit]


class RequestLedger:
    """Append one compact event per runtime run; never stores full prompts."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path).resolve()

    def append(self, event: dict[str, Any]) -> None:
        record = {
            "event_id": event.get("event_id") or new_id("req"),
            "occurred_at": event.get("occurred_at") or iso(),
            "run_id": str(event.get("run_id", "")),
            "request_summary": _safe_summary(str(event.get("request_summary", ""))),
            "status": str(event.get("status", "UNKNOWN")),
            "duration_s": event.get("duration_s"),
            "entry_agent": str(event.get("entry_agent", "")),
            "task_count": int(event.get("task_count", 0)),
            "task_statuses": dict(event.get("task_statuses", {})),
            "memory_proposals": int(event.get("memory_proposals", 0)),
            "error_count": int(event.get("error_count", 0)),
            "review_verdicts": list(event.get("review_verdicts", [])),
            "improvement_candidates": int(event.get("improvement_candidates", 0)),
        }
        payload = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with _LOCK:
            fd = os.open(self.path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
            try:
                os.write(fd, payload)
            finally:
                os.close(fd)
