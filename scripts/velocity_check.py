#!/usr/bin/env python3
"""Автоматизация скорости: реальные коммиты за 60 минут против планки 36/час."""
import json, os, urllib.request, datetime

REPOS = ["vana30421-cpu/BOTFACTORY-OC", "vana30421-cpu/botfactory"]
GOAL = 54
TOKEN = os.environ.get("GITHUB_TOKEN", "")

since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=60)).isoformat()
total = 0
rows = []
for repo in REPOS:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/commits?since={since}&per_page=100",
        headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "velocity-check"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        n = len(json.load(r))
    total += n
    rows.append({"repo": repo, "commits": n})
out = {
    "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "goal": GOAL,
    "commits_last_hour": total,
    "repos": rows,
    "status": "OK" if total >= GOAL else "BELOW_GOAL",
}
os.makedirs("ai/memory/growth", exist_ok=True)
with open("ai/memory/growth/velocity.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False))
