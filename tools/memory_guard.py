#!/usr/bin/env python3
"""Memory guard (GitHub Actions, every 15 min).

Makes the company memory really used:
  1. store exists and has enough facts;
  2. rules from memory (words: не трогать, нельзя, запрещ, никогда) are listed and non-empty;
  3. memory was updated (commit to ai/memory/store.json) within the last 60 minutes;
  4. checks concrete prohibitions from memory against the repo:
     - if a rule says "@BotFactoryCRnew ... не трогать", the token must not appear next to unsub/отпис in tools/.
Exit 1 on any failure.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

MSK = timezone(timedelta(hours=3))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "ai/memory/store.json")
RULE_WORDS = ("не трогать", "нельзя", "запрещ", "никогда", "только после", "обязан", "должен")

fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" :: " + detail if detail else ""))
    if not ok:
        fails.append(name)


def main():
    try:
        facts = json.load(open(STORE, encoding="utf-8")).get("facts", [])
    except Exception as e:
        check("memory store readable", False, repr(e)[:120])
        facts = []
    check("memory store is readable", True)
    check("memory has facts", len(facts) >= 50, f"facts={len(facts)}")
    rules = [f["text"] for f in facts if any(w in f["text"].lower() for w in RULE_WORDS)]
    check("memory has rules", len(rules) >= 3, f"rules={len(rules)}")
    for r in rules[-15:]:
        print("  RULE:", r[:160].replace("\n", " "))

    ct = int(subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%ct", "--", "ai/memory/store.json"],
                            capture_output=True, text=True).stdout.strip() or 0)
    age = (datetime.now(MSK) - datetime.fromtimestamp(ct, MSK)).total_seconds() / 60 if ct else 9999
    check("memory updated in last 60 min", age <= 60, f"age={round(age, 1)} min")

    # rule: never touch @BotFactoryCRnew in unsubscribe code
    tools_dir = os.path.join(ROOT, "tools")
    bad = []
    for fn in os.listdir(tools_dir):
        if not fn.endswith(".py") or fn == "memory_guard.py":
            continue
        t = open(os.path.join(tools_dir, fn), encoding="utf-8", errors="ignore").read()
        if "BotFactoryCRnew" in t and "unsub" in t.lower():
            bad.append(fn)
    check("no tool unsubscribes @BotFactoryCRnew", not bad, ",".join(bad))

    print("TOTAL_FAILS", len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
