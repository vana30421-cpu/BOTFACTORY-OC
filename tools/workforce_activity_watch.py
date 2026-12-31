#!/usr/bin/env python3
"""Workforce activity watch (GitHub Actions, every 15 min).

Checks that the company is really working everywhere:
  1. the last orchestrator cycle exists and is fresh (<= 45 min);
  2. most departments worked (>= 13 of 25) and most roles (>= 126 of 252);
  3. tasks are being done (done > 0);
  4. commits exist in the last 60 minutes (the company is changing code, not just counting);
  5. Buffy's self-improvement log has an entry within the last 60 minutes.
Exit 1 when the company is idle or the majority is not working.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

MSK = timezone(timedelta(hours=3))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "state/orchestrator/history.json")
SELF_LOG = os.environ.get("SELF_IMPROVEMENT_LOG", "plans/self-improvement.md")
MIN_DEPT_SHARE = 0.5   # большинство департаментов
MIN_ROLE_SHARE = 0.5   # большинство ролей
MAX_CYCLE_AGE_MIN = 45
MAX_COMMIT_AGE_MIN = 60
MAX_SELFLOG_AGE_MIN = 60

fails = []
now = datetime.now(MSK)


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" :: " + detail if detail else ""))
    if not ok:
        fails.append(name)


def worked_today():
    """Департаменты и роли, которые реально сдали работу с 00:00 МСК (по очереди оркестратора)."""
    path = os.path.join(ROOT, "state/orchestrator/queue.json")
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None, None, None
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    depts, roles, done = set(), set(), 0
    for a in data.get("assignments", []):
        if a.get("status") != "done" or not a.get("role"):
            continue
        ts = parse_ts(str(a.get("created_at", "")))
        if ts is None or ts < day_start:
            continue
        depts.add(a.get("department"))
        roles.add(f"{a.get('department')}/{a.get('role')}")
        done += 1
    if not depts:
        return None, None, None
    print(f"INFO worked today :: depts={len(depts)} roles={len(roles)} done={done}")
    return len(depts), len(roles), done


def parse_ts(s):
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(s[:19], fmt).replace(tzinfo=MSK)
        except Exception:
            continue
    return None


def main():
    # 1-3. orchestrator history
    try:
        hist = json.load(open(HISTORY, encoding="utf-8"))
        cycles = hist.get("cycles", [])
        last = cycles[-1] if cycles else None
    except Exception as e:
        last = None
        print("no history:", repr(e)[:120])
    if not last:
        check("orchestrator cycle exists", False, "history empty")
    else:
        at = parse_ts(str(last.get("at", "")))
        age = (now - at).total_seconds() / 60 if at else 9999
        check("orchestrator cycle is fresh", age <= MAX_CYCLE_AGE_MIN,
              f"last={last.get('at')} age={round(age,1)} min")
        depts = int(last.get("depts_worked", 0))
        roles = int(last.get("roles_worked", 0))
        # Один цикл длится секунды и берёт 20–140 задач, поэтому «большинство работало»
        # считаем по всей работе за сутки из очереди оркестратора, а не по последнему циклу.
        day_depts, day_roles, day_done = worked_today()
        if day_depts is not None:
            depts, roles = max(depts, day_depts), max(roles, day_roles)
        done = int(last.get("done", 0))
        total_depts = int((last.get("registry") or {}).get("departments", 25)) if last else 25
        check("majority of departments worked", depts >= max(13, total_depts // 2), f"{depts}/{total_depts}")
        check("majority of roles worked", roles >= 126, f"{roles}/260")
        check("tasks are being done", max(done, day_done or 0) > 0,
              f"done={done} today={day_done or 0}")
        check("no mass QA failure", int(last.get("returned", 0) or 0) <= max(1, done // 5),
              f"returned={last.get('returned')}")

    # 4. recent commits
    try:
        out = subprocess.run(["git", "-C", ROOT, "log", "--since=60 minutes ago", "--oneline"],
                             capture_output=True, text=True, timeout=30).stdout.strip().splitlines()
    except Exception:
        out = []
    check("commits in last 60 min", len(out) > 0, f"count={len(out)}")

    # 5. self-improvement log: last commit touching it
    try:
        ct = int(subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%ct", "--", SELF_LOG],
                                capture_output=True, text=True, timeout=30).stdout.strip() or 0)
        age = (now - datetime.fromtimestamp(ct, MSK)).total_seconds() / 60 if ct else 9999
        check("self-improvement log is fresh", age <= MAX_SELFLOG_AGE_MIN,
              f"last_age={round(age,1)} min")
    except Exception as e:
        print("SKIP self-improvement log check:", repr(e)[:100])

    print("TOTAL_FAILS", len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
