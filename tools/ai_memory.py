#!/usr/bin/env python3
"""AI memory in the style of mem0ai/mem0, local and free (no API keys).

Store: ai/memory/store.json - list of facts {id, text, tags, created, updated}.
Commands:
  sync            add new lines from plans/self-improvement.md that are not stored yet
  add "text"      add one fact
  search "query"  find facts by words (like mem0 search)
  stats           counts
Every 15 minutes GitHub Actions runs sync and commits the store.
"""
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

MSK = timezone(timedelta(hours=3))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "ai/memory/store.json")
SOURCES = [os.path.join(ROOT, p) for p in (
    "plans/self-improvement.md",
    "ai/memory/lessons-learned.md",
    "plans/autonomous-portfolio-2026-12-30.md",
    "plans/github-actions-trusted-tasks.md",
)]
MAX_FACTS = 500


def load():
    if not os.path.exists(STORE):
        return {"facts": []}
    try:
        return json.load(open(STORE, encoding="utf-8"))
    except Exception:
        return {"facts": []}


def save(d):
    os.makedirs(os.path.dirname(STORE), exist_ok=True)
    with open(STORE, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)


def fid(text):
    return hashlib.sha1(text.strip().encode("utf-8")).hexdigest()[:12]


def add(d, text, tags=None):
    text = " ".join(text.split())
    if len(text) < 15:
        return False
    i = fid(text)
    if any(f["id"] == i for f in d["facts"]):
        return False
    d["facts"].append({
        "id": i, "text": text[:600], "tags": tags or [],
        "created": datetime.now(MSK).isoformat(timespec="seconds"),
    })
    if len(d["facts"]) > MAX_FACTS:
        d["facts"] = d["facts"][-MAX_FACTS:]
    return True


def tokens(s):
    return {w for w in re.findall(r"[a-zа-я0-9]{3,}", s.lower())}


def sync():
    d = load()
    added = 0
    for src in SOURCES:
        if not os.path.exists(src):
            continue
        for line in open(src, encoding="utf-8"):
            line = line.strip()
            if line.startswith("- ") and len(line) > 25:
                if add(d, line[2:]):
                    added += 1
    save(d)
    print(f"sync: added={added} total={len(d['facts'])}")
    return 0


def search(q):
    d = load()
    qt = tokens(q)
    scored = []
    for f in d["facts"]:
        sc = len(qt & tokens(f["text"]))
        if sc:
            scored.append((sc, f))
    scored.sort(key=lambda x: -x[0])
    for sc, f in scored[:10]:
        print(f"[{sc}] {f['created'][:16]} {f['text'][:220]}")
    print("found", len(scored))
    return 0




RULE_WORDS = ("не трогать", "нельзя", "запрещ", "никогда", "только после", "обязан", "должен")


def rules(d):
    return [f for f in d["facts"] if any(w in f["text"].lower() for w in RULE_WORDS)]


def brief():
    d = load()
    r = rules(d)
    print("facts", len(d["facts"]), "rules", len(r))
    for f in r[-15:]:
        print("-", f["text"][:200])
    return 0


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stats"
    if cmd == "sync":
        return sync()
    if cmd == "add":
        d = load()
        ok = add(d, " ".join(sys.argv[2:]))
        save(d)
        print("added" if ok else "duplicate or too short")
        return 0
    if cmd == "search":
        return search(" ".join(sys.argv[2:]))
    if cmd == "brief":
        return brief()
    d = load()
    print("facts", len(d["facts"]), "rules", len(rules(d)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
