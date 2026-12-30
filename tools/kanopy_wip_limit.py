#!/usr/bin/env python3
"""Keep kanopy "В работе" at or below the limit (100 tasks, Founder rule 25.12.2026).

When the orchestrator pulls too many tasks into "doing", this script moves the excess
(least recently created assignments first, i.e. the newest tail of the doing list)
back to "todo" so the board stays workable.

Usage: python tools/kanopy_wip_limit.py [--limit 100] [--dry]
Requires KANOPY_* env (secrets/kanopy.env) and ../kanopy/kanopy-cli.py.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(os.path.dirname(ROOT), "kanopy", "kanopy-cli.py")


def cli(args, timeout=60):
    return subprocess.run([sys.executable, CLI] + args, capture_output=True, text=True, timeout=timeout)


def doing_ids(project):
    out = cli(["list", "--project", project, "--status", "doing"])
    ids = []
    for line in out.stdout.splitlines():
        m = re.search(r"#(\d+)", line)
        if m:
            ids.append(m.group(1))
    return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--project", default=os.environ.get("KANOPY_PROJECT", "BotFACTORY Creator"))
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    ids = doing_ids(a.project)
    print("doing now:", len(ids), "limit:", a.limit)
    if len(ids) <= a.limit:
        print("ok, nothing to move")
        return 0
    excess = len(ids) - a.limit
    to_move = ids[-excess:]
    print("moving back to todo:", len(to_move))
    moved = 0
    for i in to_move:
        if a.dry:
            print("would move", i)
        else:
            out = cli(["move", i, "todo"])
            if out.returncode == 0:
                moved += 1
    print("moved:", moved)
    return 0


if __name__ == "__main__":
    sys.exit(main())
