"""Tests for persistent, deterministic improvement retrospectives."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from companyos.memory.improvement import ImprovementJournal


class ImprovementJournalTest(unittest.TestCase):
    def _run(self, *, status="COMPLETED", task_status="COMPLETED", attempts=1, errors=None):
        task = SimpleNamespace(id="task_1", status=SimpleNamespace(value=task_status), attempts=attempts)
        return SimpleNamespace(
            id="run_1", request="Ship a feature", status=SimpleNamespace(value=status),
            graph=[task], reviews=[], errors=errors or [], duration_s=1.25,
        )

    def test_records_no_change_reason_when_no_defect_observed(self):
        with tempfile.TemporaryDirectory() as tmp:
            row = ImprovementJournal(Path(tmp) / "improvements.jsonl").append_run(self._run())
            self.assertEqual(row["candidates"], [])
            self.assertTrue(row["lesson"].startswith("NO_PROCESS_CHANGE"))

    def test_records_failure_and_rework_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            row = ImprovementJournal(Path(tmp) / "improvements.jsonl").append_run(
                self._run(task_status="FAILED", attempts=2, errors=["runtime failed"])
            )
            self.assertEqual(len(row["candidates"]), 2)
            self.assertEqual(row["promotion"], "HUMAN_REVIEW_REQUIRED")

    def test_persists_append_only_jsonl_and_redacts_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "improvements.jsonl"
            journal = ImprovementJournal(path)
            run = self._run()
            run.request = "api_key=example-secret"
            journal.append_run(run)
            first = path.read_text(encoding="utf-8")
            journal.append_run(self._run())
            second = path.read_text(encoding="utf-8")
            self.assertTrue(second.startswith(first))
            self.assertNotIn("example-secret", second)
            self.assertEqual(len(second.splitlines()), 2)
            json.loads(second.splitlines()[0])


if __name__ == "__main__":
    unittest.main()
