#!/usr/bin/env python3
"""Контроль реальной скорости: считает задачи по коммитам за последние 60 минут."""
import json, os, urllib.request, datetime

REPOS = ["vana30421-cpu/BOTFACTORY-OC", "vana30421-cpu/botfactory"]
TOKEN = os.environ.get("GITHUB_TOKEN", "")
GOAL = 88  # планка 19.12.2026: ×2 к 44 задачам/час (22 задачи за 15 минут)


def get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", "User-Agent": "speed-audit"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=60)).isoformat()
rows = []
total = 0
for repo in REPOS:
    data = get(f"https://api.github.com/repos/{repo}/commits?since={since}&per_page=100")
    n = len(data) if isinstance(data, list) else 0
    total += n
    rows.append((repo, n))

status = "OK" if total >= GOAL else "BELOW_GOAL"
out = {"checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "goal": GOAL, "real_commits_last_hour": total, "repos": rows, "status": status}
print(json.dumps(out, ensure_ascii=False))
with open("ai/memory/growth/speed-audit.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
