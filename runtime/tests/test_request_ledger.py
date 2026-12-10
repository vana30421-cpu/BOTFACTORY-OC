"""Append-only request ledger tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from companyos.memory.ledger import RequestLedger


class RequestLedgerTest(unittest.TestCase):
    def test_appends_one_json_event_per_call(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "memory" / "requests.jsonl"
            ledger = RequestLedger(path)
            ledger.append({"run_id": "run_1", "request_summary": "First", "status": "COMPLETED"})
            ledger.append({"run_id": "run_2", "request_summary": "Second", "status": "FAILED"})
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 2)
            self.assertEqual([row["run_id"] for row in rows], ["run_1", "run_2"])
            self.assertTrue(all(row["event_id"] and row["occurred_at"] for row in rows))

    def test_redacts_common_credentials_and_does_not_store_full_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "requests.jsonl"
            RequestLedger(path).append({
                "request_summary": "Use api_key=sk-example-secret and do the task " + ("x" * 400)
            })
            row = json.loads(path.read_text(encoding="utf-8"))
            self.assertNotIn("sk-example-secret", row["request_summary"])
            self.assertIn("[REDACTED]", row["request_summary"])
            self.assertLessEqual(len(row["request_summary"]), 240)

    def test_each_call_is_append_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "requests.jsonl"
            ledger = RequestLedger(path)
            ledger.append({"run_id": "one"})
            first = path.read_text(encoding="utf-8")
            ledger.append({"run_id": "two"})
            second = path.read_text(encoding="utf-8")
            self.assertTrue(second.startswith(first))
            self.assertEqual(len(second.splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
