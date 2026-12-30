#!/usr/bin/env python3
"""Короткий отчёт по логу цикла Department Orchestrator.

Печатает только правду из лога:
- сколько департаментов и сотрудников реально работало (только шаги с QA_PASS);
- план / готово / проверено QA / возвращено / заблокировано;
- число параллельных потоков;
- прирост к прошлому циклу;
- 1–3 решения оркестратора.

Запуск: python3 tools/orchestrator_report.py [путь-к-логу]
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "orchestrator")
HISTORY_FILE = os.path.join(STATE, "history.json")


def parse_events(path: str) -> list[dict]:
    events = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = [p.strip() for p in line.rstrip("\n").split("|")]
            if len(parts) < 2:
                continue
            ev = {"ts": parts[0], "event": parts[1]}
            for p in parts[2:]:
                if "=" in p:
                    k, v = p.split("=", 1)
                    ev[k.strip()] = v.strip()
            events.append(ev)
    return events


def main() -> int:
    if len(sys.argv) > 1:
        log_path = sys.argv[1]
    else:
        log_dir = STATE
        if not os.path.isdir(log_dir):
            print("Нет state/orchestrator — цикл ещё не запускался.")
            return 1
        logs = sorted(f for f in os.listdir(log_dir) if f.startswith("cycle-") and f.endswith(".log"))
        if not logs:
            print("Нет логов циклов в state/orchestrator.")
            return 1
        log_path = os.path.join(log_dir, logs[-1])

    events = parse_events(log_path)
    starts = [e for e in events if e["event"] == "CYCLE_START"]
    if not starts:
        print(f"В логе {log_path} нет CYCLE_START.")
        return 1
    cycle_start_idx = events.index(starts[-1])
    cycle = events[cycle_start_idx].get("cycle", "?")
    cur = [e for e in events[cycle_start_idx:]]
    end = next((e for e in cur if e["event"] == "CYCLE_END" and e.get("cycle") == cycle), None)

    planned = sum(1 for e in cur if e["event"] == "PLAN" and e.get("cycle") == cycle)
    done = sum(1 for e in cur if e["event"] == "RESULT" and e.get("cycle") == cycle)
    qa_pass_ev = [e for e in cur if e["event"] == "QA_PASS" and e.get("cycle") == cycle]
    returned = sum(1 for e in cur if e["event"] == "QA_RETURN" and e.get("cycle") == cycle)
    blocked = sum(1 for e in cur if e["event"] == "BLOCKED" and e.get("cycle") == cycle)
    depts_worked = sorted({e.get("dept") for e in qa_pass_ev if e.get("dept")})
    roles_worked = sorted({f"{e.get('dept')}/{e.get('role')}" for e in qa_pass_ev})
    reg_depts = int(starts[-1].get("registry_depts", 0) or 0)
    reg_roles = int(starts[-1].get("registry_roles", 0) or 0)
    parallel = int(end.get("parallel", 0)) if end else 0

    # Прирост к прошлому циклу из истории.
    try:
        cycles = json.load(open(HISTORY_FILE, encoding="utf-8")).get("cycles", [])
    except Exception:
        cycles = []
    prev = None
    for i, c in enumerate(cycles):
        if c.get("cycle") == cycle and i > 0:
            prev = cycles[i - 1]
            break
    growth = "прошлого цикла нет"
    if prev:
        dp = done - int(prev.get("done", 0))
        dq = len(qa_pass_ev) - int(prev.get("qa_pass", 0))
        pct = f"{dp / prev.get('done', 0) * 100:+.0f}%" if prev.get("done") else "н/п"
        growth = (f"done {dp:+d} ({pct}), QA {dq:+d}; "
                  f"было: план {prev.get('planned', 0)}, готово {prev.get('done', 0)}, "
                  f"QA {prev.get('qa_pass', 0)}, заблокировано {prev.get('blocked', 0)}, "
                  f"потоков {prev.get('parallel', 0)}")

    decisions = [e.get("text", "") for e in cur if e["event"] == "DECISION" and e.get("cycle") == cycle][:3]
    if not decisions and end:
        decisions = [f"Цикл завершён: план {planned}, готово {done}, QA {len(qa_pass_ev)}."]

    print(f"ОТЧЁТ ORCHESTRATOR · цикл {cycle}")
    print(f"Лог: {os.path.relpath(log_path, ROOT)}")
    print(f"Реестр: {reg_depts} департаментов, {reg_roles} ролей")
    print(f"Реально работали (есть результат и QA_PASS): "
          f"{len(depts_worked)}/{reg_depts} департаментов, {len(roles_worked)}/{reg_roles} сотрудников")
    if depts_worked:
        print("Департаменты с результатом: " + ", ".join(depts_worked))
    print(f"План: {planned} | Готово (результат): {done} шагов | Проверено QA: {len(qa_pass_ev)} | "
          f"Возвращено: {returned} | Заблокировано: {blocked}")
    print(f"Параллельные потоки: {parallel}")
    print(f"Прирост к прошлому циклу: {growth}")
    print("Решения оркестратора:")
    for d in decisions:
        print(f"- {d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
