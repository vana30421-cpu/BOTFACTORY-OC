#!/usr/bin/env python3
"""AI worker for GitHub Actions: uses GitHub Models (free with GITHUB_TOKEN, permission models: read).

Every 15 minutes it reads company state (orchestrator history, memory rules) and asks a strong model
for 3 concrete next actions. Output goes to plans/ai-proposals.md and is committed by the workflow.
No paid keys. Model set by env MODEL (default openai/gpt-4o-mini).
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

MSK = timezone(timedelta(hours=3))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "plans/ai-proposals.md")
ENDPOINT = "https://models.github.ai/inference/chat/completions"


def read(rel, limit=4000):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return ""
    return open(p, encoding="utf-8", errors="ignore").read()[:limit]


def ask(token, model, prompt):
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "Ты AI-работник компании BotFACTORY. Отвечай по-русски, кратко, только конкретные действия с файлами и проверкой."},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 600,
        "temperature": 0.3,
    }).encode()
    req = urllib.request.Request(ENDPOINT, data=body, method="POST", headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "Accept": "application/vnd.github+json",
    })
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            ctype = r.headers.get("Content-Type", "")
            raw = r.read().decode("utf-8", "ignore").strip()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")[:300]
        raise RuntimeError(f"HTTP {e.code}: {body}")
    if "json" not in ctype:
        if len(raw) < 40:
            raise RuntimeError(f"non-json short response ({ctype[:30]}): {raw[:120]}")
        return raw
    d = json.loads(raw)
    return d["choices"][0]["message"]["content"].strip()


def main():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("no GITHUB_TOKEN: using free gateway only")
    model = os.environ.get("MODEL", "openai/gpt-4o-mini")

    hist = read("state/orchestrator/history.json", 1500)
    rules = read("ai/rules/workforce-activity-control.md", 1500)
    mem = ""
    try:
        facts = json.load(open(os.path.join(ROOT, "ai/memory/store.json"), encoding="utf-8")).get("facts", [])
        mem = "\n".join(f["text"] for f in facts[-12:])
    except Exception:
        pass

    prompt = (
        "Состояние компании:\n" + hist + "\n\nПравила контроля:\n" + rules +
        "\n\nПоследние факты памяти:\n" + mem +
        "\n\nДай ровно 3 следующих действия для компании: что сделать, где (файл/сервис), как проверить живьём. "
        "Без общих слов. Если работают меньше 13 департаментов или меньше 126 ролей — первые действия про это."
    )
    text = None
    last_err = None
    for m in ([model, "gpt-4o-mini", "openai/gpt-4.1"] if token else []):
        try:
            text = ask(token, m, prompt)
            model = m
            break
        except Exception as e:
            last_err = e
            print("model attempt failed:", m, repr(e)[:300])
    if text is None:
        # fallback: free keyless gateways (tools/free_llm.py), they work in Actions
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from free_llm import chat as free_chat
            res = free_chat([
                {"role": "system", "content": "Ты AI-работник BotFACTORY. Отвечай по-русски, кратко, конкретные действия."},
                {"role": "user", "content": prompt},
            ], max_tokens=600)
            if isinstance(res, tuple):
                res = res[1]
            text = res if isinstance(res, str) else str(res)
            model = "free-gateway"
            print("fallback to free gateway: ok")
        except Exception as e:
            print("FAIL free gateway:", repr(e)[:200])
            print("FAIL model call:", repr(last_err)[:300])
            return 1

    now = datetime.now(MSK).strftime("%Y-%m-%d %H:%M")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prev = ""
    if os.path.exists(OUT):
        prev = open(OUT, encoding="utf-8").read()[-3000:]
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(f"# Предложения AI-работника на GitHub Actions\n\n## {now} МСК (модель {model})\n\n{text}\n\n---\n\n{prev}")
    print("OK model", model, "chars", len(text))
    print(text[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
