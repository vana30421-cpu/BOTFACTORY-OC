#!/usr/bin/env python3
"""Проверка: каждый департамент в цикле выдал реальный продукт, а не «OK»."""
import os, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "ai", "agents")
WORK = os.path.join(ROOT, "ai", "work")
TASKS = os.path.join(ROOT, "tasks", "active")
days = sorted(os.listdir(WORK))
if not days:
    print("FAIL: ai/work пуст"); sys.exit(1)
d = os.path.join(WORK, days[-1])
bad = []
depts = sorted(x for x in os.listdir(AGENTS) if os.path.isdir(os.path.join(AGENTS, x)))
for dept in depts:
    files = glob.glob(os.path.join(d, dept, "*.md"))
    if not files:
        bad.append(f"{dept}: нет файлов работы"); continue
    txt = "\n".join(open(f, encoding="utf-8").read() for f in files).lower()
    if "файлов проверено" in txt or "статус: ok" in txt:
        bad.append(f"{dept}: только проверка файлов")
    if not any(k in txt for k in ("пост", "оффер", "расчёт", "тест-кейс", "конкурент", "задача", "фича", "экран", "действие", "результат")):
        bad.append(f"{dept}: нет продукта")
    if not os.path.exists(os.path.join(TASKS, f"AUTO-{dept}.md")):
        bad.append(f"{dept}: нет задачи AUTO")
print(f"REAL_WORK_CHECK depts={len(depts)} ok={len(depts)-len(bad)} bad={len(bad)}")
for b in bad: print(" -", b)
sys.exit(1 if bad else 0)
