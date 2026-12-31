#!/usr/bin/env python3
"""Цикл саморазвития BOTFACTORY-OC (каждые 5 минут в GitHub Actions и вручную).

Алгоритм собран из открытых проектов:
- Oxforce/self-improving-agent-kit: REMEMBER -> REFLECT -> PROMOTE -> VERIFY.
- DYNO-SOFT/self-improving-loop: уроки в память, повторяющиеся -> в правила, проверка перед сдачей.
- Letta skill learning: reflection -> skill (правило/навык).
- mem0ai/mem0: память только добавляется (ADD-only), ничего не перезаписывается.

Шаги:
1. REMEMBER: перед циклом читает память (ai/memory/store.json) и правила, пишет brief в state/self-evolve/brief.md.
2. REFLECT: собирает уроки из ai/memory/lessons-learned.md, plans/self-improvement.md и свежих коммитов.
3. PROMOTE: урок, который повторился >= 2 раз и ещё не в правилах, добавляет в ai/rules/auto-lessons.md и в память.
4. VERIFY: проверяет, что файлы записаны и не пусты, пишет state/self-evolve/last.json и log.jsonl.
"""
import datetime
import hashlib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "self-evolve")
STORE = os.path.join(ROOT, "ai", "memory", "store.json")
LESSONS = os.path.join(ROOT, "ai", "memory", "lessons-learned.md")
SELF_IMPROVE = os.path.join(ROOT, "plans", "self-improvement.md")
RULES_OUT = os.path.join(ROOT, "ai", "rules", "auto-lessons.md")

os.makedirs(STATE, exist_ok=True)


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read(path, limit=200000):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()[-limit:]
    except OSError:
        return ""


def load_store():
    try:
        with open(STORE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"facts": []}


def save_store(d):
    with open(STORE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def norm_key(text):
    t = re.sub(r"\d+", " ", text.lower())
    t = re.sub(r"\s+", " ", t).strip()
    return t[:70]


def remember(store):
    rules = [x for x in store.get("facts", []) if any(w in x.get("text", "").lower() for w in ("не трогать", "нельзя", "запрещ", "только после", "обязан", "должен"))]
    facts = store.get("facts", [])
    lines = ["# Память перед циклом (%s)" % now(), "", "Правил: %d, фактов: %d" % (len(rules), len(facts)), "", "## Последние правила"]
    lines += ["- " + r.get("text", "")[:220] for r in rules[-10:]]
    lines += ["", "## Последние факты"]
    lines += ["- " + r.get("text", "")[:220] for r in facts[-10:]]
    with open(os.path.join(STATE, "brief.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return len(facts), len(rules)


def collect_lessons():
    out = []
    for line in read(LESSONS).splitlines():
        s = line.strip()
        if s.startswith("- ") and len(s) > 25:
            out.append(("lessons-learned", s[2:].strip()))
    for line in read(SELF_IMPROVE).splitlines():
        s = line.strip()
        if s.startswith("## ") and len(s) > 25:
            out.append(("self-improvement", s[3:].strip()))
    # Git-сообщения не уроки: в правила идут только уроки из lessons-learned.md и self-improvement.md.
    return out


def promote(lessons, store):
    counts = {}
    sources = {}
    for src, text in lessons:
        k = norm_key(text)
        if len(k) < 20:
            continue
        counts[k] = counts.get(k, 0) + 1
        sources.setdefault(k, (src, text))
    rules_text = read(RULES_OUT)
    existing = set(norm_key(l[2:]) for l in rules_text.splitlines() if l.startswith("- "))
    promoted = []
    for k, n in counts.items():
        if n < 2 or k in existing:
            continue
        src, text = sources[k]
        line = "- %s — %s (повторов: %d, источник: %s)" % (now()[:10], text[:180], n, src)
        promoted.append(line)
    if promoted:
        head = "# Авто-уроки (продвинуты циклом саморазвития из повторяющихся)\n\n" if not rules_text else ""
        with open(RULES_OUT, "a", encoding="utf-8") as f:
            f.write(head + "\n".join(promoted) + "\n")
        facts = store.setdefault("facts", [])
        have = set(norm_key(x.get("text", "")) for x in facts)
        for line in promoted:
            body = line[2:]
            k = norm_key(body)
            if k in have:
                continue
            facts.append({
                "id": hashlib.sha1(body.encode("utf-8")).hexdigest()[:12],
                "text": body,
                "tags": ["auto-lesson"],
                "created": now(),
            })
        save_store(store)
    return promoted


def verify(promoted):
    ok = True
    files = {}
    for p in (os.path.join(STATE, "brief.md"), RULES_OUT):
        if p == RULES_OUT and not os.path.exists(p):
            continue
        try:
            files[os.path.basename(p)] = os.path.getsize(p)
            ok = ok and files[os.path.basename(p)] > 0
        except OSError:
            ok = False
    return ok, files


def main():
    store = load_store()
    n_facts, n_rules = remember(store)
    lessons = collect_lessons()
    promoted = promote(lessons, store)
    ok, files = verify(promoted)
    result = {
        "at": now(),
        "remember": {"facts": n_facts, "rules": n_rules},
        "reflect": {"lessons": len(lessons)},
        "promote": {"promoted": len(promoted)},
        "verify": {"ok": ok, "files": files},
    }
    with open(os.path.join(STATE, "last.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    with open(os.path.join(STATE, "log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")
    print("SELF-EVOLVE %s: память %d фактов/%d правил, уроков %d, продвинуто %d, проверка %s" % (
        result["at"], n_facts, n_rules, len(lessons), len(promoted), "ok" if ok else "fail"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
