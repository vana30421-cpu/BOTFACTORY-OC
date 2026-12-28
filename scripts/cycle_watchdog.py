#!/usr/bin/env python3
"""Сторожевой таймер фонового цикла Creator.

Смотрит на самый свежий отчёт в ai/memory/cycles/ (файлы YYYY-MM-DD-HHMM.md,
время в имени — МСК). Если отчёт старше 30 минут или отчётов нет, пишет алерт
в ai/memory/alerts/YYYY-MM-DD-HHMM.md и печатает ALERT.

Запуск: python3 scripts/cycle_watchdog.py [--max-age 30]
Код возврата 0 всегда: алерт фиксируется файлом в репозитории.
"""
import os
import re
import sys
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CYCLES_DIR = os.path.join(ROOT, "ai", "memory", "cycles")
ALERTS_DIR = os.path.join(ROOT, "ai", "memory", "alerts")
MSK = timezone(timedelta(hours=3))
NAME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-(\d{2})(\d{2})\.md$")


def latest_cycle():
    if not os.path.isdir(CYCLES_DIR):
        return None, None
    best = (None, None)
    for name in os.listdir(CYCLES_DIR):
        m = NAME_RE.match(name)
        if not m:
            continue
        try:
            ts = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)),
                          int(m.group(4)), int(m.group(5)), tzinfo=MSK)
        except ValueError:
            continue
        if best[1] is None or ts > best[1]:
            best = (name, ts)
    return best


def main():
    max_age = 30
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--max-age" and i + 1 < len(args):
            max_age = int(args[i + 1])
    now = datetime.now(MSK)
    name, ts = latest_cycle()
    age = None if ts is None else int((now - ts).total_seconds() // 60)
    if age is not None and age <= max_age:
        print(f"WATCHDOG OK: последний отчёт {name}, возраст {age} мин (порог {max_age})")
        return 0
    os.makedirs(ALERTS_DIR, exist_ok=True)
    alert_name = now.strftime("%Y-%m-%d-%H%M") + ".md"
    alert_path = os.path.join(ALERTS_DIR, alert_name)
    last_line = (f"`ai/memory/cycles/{name}` ({ts.strftime('%Y-%m-%d %H:%M')} МСК), "
                 f"возраст {age} мин" if name is not None else "отчётов в ai/memory/cycles/ нет")
    text = "\n".join([
        "Фон компании Creator",
        "",
        "# Алерт: фоновый цикл остановился",
        "",
        f"- Время проверки (МСК): {now.strftime('%Y-%m-%d %H:%M')}",
        f"- Последний отчёт: {last_line}",
        f"- Порог: {max_age} мин",
        "- Проверка: scripts/cycle_watchdog.py, workflow .github/workflows/cycle-watchdog-15min.yml",
        "- Что сделать фаундеру: открыть Actions -> dept-parallel-cycle и нажать Run workflow; "
        "если запусков нет в расписании, включить внешний cron на workflow_dispatch.",
        "",
    ])
    with open(alert_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"ALERT: {last_line}; файл ai/memory/alerts/{alert_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
