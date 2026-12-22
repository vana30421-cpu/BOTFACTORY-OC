#!/usr/bin/env python3
"""Автоматизация скорости: выполненные задачи по логам циклов за 60 минут.

Цель Егора: 30–50 задач в час. Источник: ai/orchestration/dept-reports/cycles.jsonl.
"""
import json
import os
from datetime import datetime, timezone

from speed_audit import GOAL_MAX, GOAL_MIN, GROWTH, main as speed_main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    speed_main()
    out = json.load(open(os.path.join(GROWTH, "speed-audit.json"), encoding="utf-8"))
    vel = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "goal": GOAL_MIN,
        "goal_max": GOAL_MAX,
        "tasks_last_hour": out["tasks_done_last_hour"],
        "cycles_last_hour": out["cycles_last_hour"],
        "status": out["status"],
        "source": out["source"],
    }
    os.makedirs(GROWTH, exist_ok=True)
    with open(os.path.join(GROWTH, "velocity.json"), "w", encoding="utf-8") as fh:
        json.dump(vel, fh, ensure_ascii=False, indent=2)
    print(json.dumps(vel, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
