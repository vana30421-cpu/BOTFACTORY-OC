#!/usr/bin/env python3
"""Автоматизация: проверка синтаксиса creatorbot_topup_fixed.js из main botfactory через node --check."""
import json, os, subprocess, sys, tempfile, urllib.request, datetime

TOKEN = os.environ.get("GITHUB_TOKEN", "")
URL = "https://api.github.com/repos/vana30421-cpu/botfactory/contents/creatorbot_topup_fixed.js?ref=main"
req = urllib.request.Request(URL, headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github.raw", "User-Agent": "main-syntax-check"})
with urllib.request.urlopen(req, timeout=60) as r:
    data = r.read()
with tempfile.NamedTemporaryFile(suffix=".js", delete=False) as f:
    f.write(data)
    path = f.name
p = subprocess.run(["node", "--check", path], capture_output=True, text=True)
os.unlink(path)
out = {
    "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "bytes": len(data),
    "syntax": "OK" if p.returncode == 0 else "FAIL",
    "stderr": p.stderr[-500:],
}
os.makedirs("ai/memory/growth", exist_ok=True)
with open("ai/memory/growth/main-syntax-check.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False))
sys.exit(p.returncode)
