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

# Цель Егора 19.12.2026: каждый час реальная скорость +10% к прошлому часу.
now = datetime.datetime.now(datetime.timezone.utc)
hour_key = now.strftime("%Y-%m-%dT%H")
hist_path = "ai/memory/growth/speed-history.json"
try:
    hist = json.load(open(hist_path)) if os.path.exists(hist_path) else {}
except Exception:
    hist = {}
prev_vals = [v for k, v in hist.items() if k < hour_key and v > 0]
prev_hour = prev_vals[-1] if prev_vals else 10
target_10pct = -(-prev_hour * 110 // 100)  # ceil(+10%)
status = "OK" if total >= target_10pct else "BELOW_GOAL"
out = {"checked_at": now.isoformat(), "goal_10pct_next_hour": target_10pct, "prev_hour": prev_hour, "long_goal": GOAL,
       "real_commits_last_hour": total, "repos": rows, "status": status}
print(json.dumps(out, ensure_ascii=False))
with open("ai/memory/growth/speed-audit.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
hist[hour_key] = max(total, hist.get(hour_key, 0))
with open(hist_path, "w") as f:
    json.dump(dict(sorted(hist.items())), f, ensure_ascii=False, indent=2)
