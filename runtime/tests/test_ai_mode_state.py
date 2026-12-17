"""Shared AI mode state files and local cycle runner."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from . import support


class AiModeStateTest(unittest.TestCase):
    def test_config_parses_and_declares_modes(self) -> None:
        path = support.REPO_ROOT / "ai" / "orchestration" / "ai-modes.config.json"
        config = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(config["schema_version"], "1.0.0")
        self.assertIn("interactive_frictionless", config["modes"])
        self.assertIn("autonomous", config["modes"])
        self.assertEqual(config["scheduler"]["local_interval_minutes"], 1)
        self.assertEqual(config["scheduler"]["backup_interval_minutes"], 5)
        self.assertTrue(config["scheduler"]["no_paid_server"])

    def test_queue_and_lease_templates_parse(self) -> None:
        for name in ("ai-task-queue.template.json", "ai-task-leases.template.json"):
            path = support.REPO_ROOT / "ai" / "memory" / name
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["schema_version"], "1.0.0")
            self.assertIn("tasks" if "queue" in name else "leases", data)

    def test_state_files_parse(self) -> None:
        queue = json.loads((support.REPO_ROOT / "ai" / "memory" / "ai-task-queue.json").read_text(encoding="utf-8"))
        leases = json.loads((support.REPO_ROOT / "ai" / "memory" / "ai-task-leases.json").read_text(encoding="utf-8"))
        self.assertIsInstance(queue["tasks"], list)
        self.assertIsInstance(leases["leases"], list)

    def test_cycle_check_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/ai_mode_cycle.py", "--check"],
            cwd=support.REPO_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        self.assertIn("AI mode state: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
