#!/usr/bin/env python3
"""Автономный самоулучшающийся цикл (без лимитов сессий, бесплатно).
Собирает последние прогоны GitHub Actions, находит упавшие, пишет отчёт
в ai/memory/self-improvement/ и открывает/обновляет issue со списком дыр.
Если issue недоступны (например, Issues выключены — HTTP 410), отчёт всё равно
пишется, а ошибка issues фиксируется строкой в отчёте.
"""
import json, os, sys, urllib.request, urllib.error, datetime

REPO = os.environ.get("GITHUB_REPOSITORY", "vana30421-cpu/BOTFACTORY-OC")
TOK = os.environ.get("GITHUB_TOKEN", "")
API = "https://api.github.com"

def req(path, method="GET", data=None):
    r = urllib.request.Request(API + path, method=method,
        headers={"Authorization": f"Bearer {TOK}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"},
        data=json.dumps(data).encode() if data else None)
    with urllib.request.urlopen(r, timeout=25) as f:
        return json.load(f)

def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    try:
        runs = req(f"/repos/{REPO}/actions/runs?per_page=60").get("workflow_runs", [])
    except Exception as e:
        runs = []
        print(f"WARN: не удалось получить список прогонов: {e}")
    failed = [r for r in runs if r.get("conclusion") == "failure"]
    lines = [f"## {now}", f"Прогонов: {len(runs)}, упало: {len(failed)}"]
    for r in failed[:10]:
        lines.append(f"- FAIL {r['name']} #{r['run_number']} ({r['created_at']}, {r['html_url']})")
    try:
        title = "Самоулучшение: упавшие проверки"
        body = "\n".join(lines)
        issues = req(f"/repos/{REPO}/issues?state=open&per_page=30")
        mine = [i for i in issues if i.get("title") == title]
        if failed:
            if mine:
                req(f"/repos/{REPO}/issues/{mine[0]['number']}", "PATCH", {"body": body})
            else:
                req(f"/repos/{REPO}/issues", "POST", {"title": title, "body": body})
        elif mine:
            req(f"/repos/{REPO}/issues/{mine[0]['number']}", "PATCH", {"state": "closed", "body": body})
    except urllib.error.HTTPError as e:
        lines.append(f"WARN: issue не обновлён — HTTP {e.code} ({'Issues выключены в репозитории' if e.code == 410 else e.reason})")
        print(lines[-1])
    except Exception as e:
        lines.append(f"WARN: issue не обновлён — {e}")
        print(lines[-1])
    os.makedirs("ai/memory/self-improvement", exist_ok=True)
    with open("ai/memory/self-improvement/latest.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open("ai/memory/self-improvement/history.log", "a", encoding="utf-8") as f:
        f.write(" | ".join(lines[:2]) + "\n")
    print("\n".join(lines[:3]))

if __name__ == "__main__":
    main()
