#!/usr/bin/env python3
"""Task generator: keeps the kanopy queue full with real BotFACTORY work.

Why: the orchestrator pool ran dry (planned=0, skipped_dups=542), so roles stayed at ~68/252.
This tool adds concrete tasks to kanopy when the todo count is low.

Sources (real work only):
  1. plans/backlog-seed.md  - curated list of concrete work items (one per line, prefix "- ")
  2. plans/ai-proposals.md  - AI worker proposals (numbered lines with actions)

Usage:
  python tools/task_generator.py --min-todo 120 --max 40 [--dry]
Requires env KANOPY_* the same way as kanopy/kanopy-cli.py (set by secrets/kanopy.env).
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(os.path.dirname(ROOT), "kanopy/kanopy-cli.py")
PROJECT = os.environ.get("KANOPY_PROJECT", "BotFACTORY Creator")


def run(args, timeout=60):
    return subprocess.run([sys.executable, CLI] + args, capture_output=True, text=True, timeout=timeout)


def existing_titles():
    out = run(["list", "--project", PROJECT, "--status", "todo"])
    titles = set()
    for line in out.stdout.splitlines():
        t = re.sub(r"^\s*[#\-\*\d\.\)]+\s*", "", line).strip().lower()
        if len(t) > 10:
            titles.add(t[:80])
    return titles


def todo_count():
    out = run(["list", "--project", PROJECT, "--status", "todo"])
    return len([l for l in out.stdout.splitlines() if l.strip()])


def candidates():
    items = []
    seed = os.path.join(ROOT, "plans/backlog-seed.md")
    if os.path.exists(seed):
        for line in open(seed, encoding="utf-8"):
            line = line.strip()
            if line.startswith("- ") and len(line) > 15:
                items.append(line[2:].strip())
    prop = os.path.join(ROOT, "plans/ai-proposals.md")
    if os.path.exists(prop):
        text = open(prop, encoding="utf-8").read()[:6000]
        for m in re.finditer(r"^\s*\d+\.\s+\*\*(.+?)\*\*[:：]?\s*(.+)$", text, re.M):
            title = (m.group(1) + ": " + m.group(2))[:160]
            items.append(re.sub(r"\s+", " ", title).strip())
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-todo", type=int, default=120)
    ap.add_argument("--max", type=int, default=40)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    have = todo_count()
    print("todo now:", have)
    if have >= a.min_todo:
        print("queue is full enough, nothing to add")
        return 0

    titles = existing_titles()
    added = 0
    for title in candidates():
        if added >= a.max or have + added >= a.min_todo:
            break
        key = title.lower()[:80]
        if key in titles:
            continue
        if a.dry:
            print("would add:", title[:100])
        else:
            out = run(["add", title, "--project", PROJECT, "--priority", "2"])
            line = (out.stdout or out.stderr).strip().splitlines()[-1] if (out.stdout or out.stderr) else ""
            print(line[:120])
        added += 1
    print("added:", added)
    return 0


if __name__ == "__main__":
    sys.exit(main())
