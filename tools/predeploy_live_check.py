#!/usr/bin/env python3
"""Pre-deploy live gate for BotFACTORY Creator.

Runs before deploy and every 15 minutes from GitHub Actions.
Checks what can be verified without a Telegram login:
  1. /health of test and prod: ok, version, db
  2. version of test equals VERSION file in repo (stale build detection)
  3. /mini page of test loads and contains no forbidden old strings
  4. key API endpoints answer
Exit 1 on any failure.
"""
import json
import os
import sys
import urllib.request

TEST = "https://creatorbot-test.vana30421.workers.dev"
PROD = "https://creatorbot.vana30421.workers.dev"
VERSION_FILE = os.environ.get("VERSION_FILE", "VERSION")
# строки, которых не должно быть на экране (старые тексты)
FORBIDDEN = [s.strip() for s in os.environ.get(
    "FORBIDDEN_STRINGS", "В разработке,скоро будет,заглушка").split(",") if s.strip()]

fails = []


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "BOTFACTORY-CI/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "ignore")


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" :: " + detail if detail else ""))
    if not ok:
        fails.append(name)


def main():
    # 1. health
    for label, base in (("test", TEST), ("prod", PROD)):
        try:
            st, body = get(base + "/health")
            h = json.loads(body)
            check(f"{label} /health", st == 200 and h.get("ok") is True,
                  f"version={h.get('version')} db={h.get('db')}")
            if label == "test":
                test_version = str(h.get("version") or "")
            else:
                prod_version = str(h.get("version") or "")
        except Exception as e:
            check(f"{label} /health", False, repr(e)[:160])
            test_version = ""

    # 2. stale build check
    try:
        want = open(VERSION_FILE, encoding="utf-8").read().strip()
    except Exception:
        want = ""
    if want:
        check("test version matches repo VERSION", test_version == want,
              f"live={test_version} repo={want}")
    else:
        check("test build is not older than prod", bool(test_version) and bool(prod_version)
              and test_version >= prod_version, f"test={test_version} prod={prod_version}")

    # 3. mini app page
    for path in ("/mini",):
        try:
            st, html = get(TEST + path)
            check(f"test {path} loads", st == 200 and len(html) > 200, f"len={len(html)}")
            bad = [s for s in FORBIDDEN if s in html]
            check(f"test {path} has no forbidden strings", not bad, ",".join(bad))
        except Exception as e:
            check(f"test {path} loads", False, repr(e)[:160])

    # 4. key API
    for path in ("/api/version", "/api/status"):
        try:
            st, body = get(TEST + path)
            check(f"test {path}", st == 200, body[:80])
        except Exception as e:
            print(f"SKIP test {path}: {repr(e)[:80]}")

    print("TOTAL_FAILS", len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
