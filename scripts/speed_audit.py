#!/usr/bin/env python3
"""Контроль скорости по логам облачных циклов.

Считает выполненные задачи (роль-шаги) из ai/orchestration/dept-reports/cycles.jsonl
за последние 60 минут. Цель Егора: 30–50 задач в час. Файлы ролей и коммиты
не используются как подмена: только записи логов циклов.
"""
import json
import os
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CYCLES = os.path.join(ROOT, "ai", "orchestration", "dept-reports", "cycles.jsonl")
GROWTH = os.path.join(ROOT, "ai", "memory", "growth")
GOAL_MIN = 30
GOAL_MAX = 50
MSK = timezone(timedelta(hours=3))


def main():
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(minutes=60)
    total = 0
    cycles = 0
    findings = 0
    roles = 0
    if os.path.exists(CYCLES):
        with open(CYCLES, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                    ts = datetime.fromisoformat(rec["at"])
                except Exception:
                    continue
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=MSK)
                if ts >= cutoff:
                    cycles += 1
                    total += int(rec.get("tasks_done", 0))
                    findings += int(rec.get("findings", 0))
                    roles += int(rec.get("roles_ok", 0))
    status = "OK" if total >= GOAL_MIN else "BELOW_GOAL"
    out = {
        "checked_at": now.isoformat(),
        "source": "ai/orchestration/dept-reports/cycles.jsonl",
        "goal_min": GOAL_MIN,
        "goal_max": GOAL_MAX,
        "cycles_last_hour": cycles,
        "roles_done_last_hour": roles,
        "tasks_done_last_hour": total,
        "findings_last_hour": findings,
        "status": status,
    }
    os.makedirs(GROWTH, exist_ok=True)
    with open(os.path.join(GROWTH, "speed-audit.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    hist_path = os.path.join(GROWTH, "speed-history.json")
    try:
        hist = json.load(open(hist_path, encoding="utf-8"))
    except Exception:
        hist = {}
    hist[now.strftime("%Y-%m-%dT%H")] = total
    with open(hist_path, "w", encoding="utf-8") as fh:
        json.dump(dict(sorted(hist.items())), fh, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
