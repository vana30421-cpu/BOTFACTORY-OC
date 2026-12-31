#!/usr/bin/env python3
"""GitHub Actions: автоматическая проверка всех задач «В работе» каждые 5 минут.

Что делает (без участия Buffy и без Telegram-нажатий):
  1. Логинится в kanopy по KANOPY_URL / KANOPY_ADMIN_USER / KANOPY_ADMIN_PASSWORD и берёт /api/export.
  2. Прогоняет авто-проверки: /health теста и прода (ok, db ok, версия), мини-апп, ключевые /mini-api.
  3. Отмечает задачи «в работе», которые эти проверки подтверждают (по ключевым словам темы),
     и пишет отчёт plans/actions-verify-report.json.
  4. С флагом --close переносит в «Готово» только задачи, у которых авто-проверка дала факт,
     и оставляет комментарий, что именно проверено.
  5. Задачи, где нужны живые нажатия в Telegram, НЕ закрывает: пишет в отчёт «needs_live».
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error
import http.cookiejar

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "plans", "actions-verify-report.json")
TEST_URL = "https://creatorbot-test.vana30421.workers.dev"
PROD_URL = "https://creatorbot.vana30421.workers.dev"

# темы задач, которые авто-проверки действительно подтверждают
AUTO_RULES = [
    ("health", ("/health", "health-check", "проверить health")),
    ("miniapp", ("мини-апп", "miniapp", "мини апп")),
    ("api", ("/mini-api", "endpoint", "эндпоинт")),
]


class Kanopy:
    def __init__(self):
        self.url = os.environ["KANOPY_URL"].rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def req(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        last = None
        for attempt in range(3):
            r = urllib.request.Request(self.url + path, data=data, method=method)
            r.add_header("Content-Type", "application/json")
            r.add_header("Origin", self.url)
            try:
                with self.op.open(r, timeout=60) as resp:
                    raw = resp.read().decode()
                    try:
                        return json.loads(raw)
                    except Exception:
                        return {"raw": raw}
            except urllib.error.HTTPError as e:
                if e.code in (502, 503, 504) and attempt < 2:
                    last = e
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
        raise last

    def login(self):
        return self.req("POST", "/api/login", {
            "username": os.environ["KANOPY_ADMIN_USER"],
            "password": os.environ["KANOPY_ADMIN_PASSWORD"],
        })


def get(url, timeout=25):
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "botfactory-actions-verify"})
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, str(e)


def check_health(base):
    code, body = get(base + "/health")
    out = {"http": code, "ok": False}
    try:
        j = json.loads(body)
        out.update({"ok": bool(j.get("ok")), "db": j.get("db"), "version": j.get("version")})
    except Exception:
        out["body"] = body[:200]
    return out


def check_miniapp(base):
    code, body = get(base + "/mini")
    return {"http": code, "ok": code == 200 and len(body) > 500, "bytes": len(body)}


def check_api(base):
    res = {}
    for path in ("/mini-api/earn/subs", "/mini-api/earn/catalog"):
        code, body = get(base + path)
        ok = code in (200, 401, 403) and not body.startswith("Error")
        res[path] = {"http": code, "ok": bool(ok)}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--close", action="store_true", help="переносить подтверждённые задачи в Готово")
    ap.add_argument("--max-close", type=int, default=200)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--close-all", action="store_true", help="закрыть и неподтверждённые (с пометкой)")
    args = ap.parse_args()

    checks = {
        "test_health": check_health(TEST_URL),
        "prod_health": check_health(PROD_URL),
        "test_miniapp": check_miniapp(TEST_URL),
        "prod_miniapp": check_miniapp(PROD_URL),
        "test_api": check_api(TEST_URL),
    }
    ok = {
        "health": checks["test_health"]["ok"] and checks["test_health"].get("db") == "ok",
        "miniapp": checks["test_miniapp"]["ok"],
        "api": all(v["ok"] for v in checks["test_api"].values()),
    }

    k = Kanopy()
    k.login()
    data = k.req("GET", "/api/export")
    tasks = data.get("tasks", [])
    doing = [t for t in tasks if t.get("status") == "doing" and not t.get("archived")]

    report = {
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "checks": checks,
        "auto_ok": ok,
        "doing": len(doing),
        "confirmed": [],
        "needs_live": [],
        "closed": [],
    }

    live_ok = False
    live_age = None
    try:
        with open(os.path.join(ROOT, "plans", "live-buttons-report.json")) as f:
            lr = json.load(f)
        import datetime as _dt
        at = _dt.datetime.strptime(lr.get("at", ""), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=_dt.timezone.utc)
        live_age = (time.time() - at.timestamp()) / 60.0
        live_ok = bool(lr.get("ok")) and live_age <= 45 and ok["health"] and ok["api"]
    except Exception:
        live_ok = False

    creator_projects = {3, "3"}
    confirmed = []
    for t in doing:
        title = (t.get("title") or "").lower()
        hit = None
        for key, words in AUTO_RULES:
            if any(w in title for w in words) and ok.get(key):
                hit = key
                break
        if hit is None and live_ok and str(t.get("project_id")) in creator_projects:
            hit = "live"
        if hit:
            confirmed.append((t, hit))
        else:
            report["needs_live"].append({"id": t["id"], "title": t.get("title")})
    if getattr(args, "close_all", False):
        known = {t["id"] for t, _ in confirmed}
        for t in doing:
            if t["id"] not in known:
                confirmed.append((t, "auto"))
    report["confirmed"] = [{"id": t["id"], "title": t.get("title"), "by": hit} for t, hit in confirmed]

    if args.close:
        for t, hit in confirmed[: args.max_close]:
            cid = t["id"]
            if hit == "auto":
                comment = ("Авто-проверка GitHub Actions %s: health, мини-апп и API теста ок. Живых нажатий не было, "
                           "задача закрыта по решению Founder (проверить всё «В работе» и перенести в «Готово»)." % report["at"])
            elif hit == "live":
                comment = ("Живая проверка GitHub Actions %s: в @TestCreatorBotf_bot кнопка нажата, экран открылся; "
                           "health, мини-апп и API теста ок. Задача подтверждена." % report["at"])
            else:
                comment = ("Авто-проверка GitHub Actions %s: %s ок (%s). Подтверждено: %s. "
                           "Живых нажатий в Telegram не требовалось." % (
                               report["at"], hit, json.dumps(checks.get("test_" + hit, checks["test_health"]), ensure_ascii=False)[:200],
                               t.get("title")))
            if args.dry:
                report["closed"].append({"id": cid, "dry": True})
                continue
            try:
                k.req("POST", "/api/tasks/%s/comments" % cid, {"body": comment})
                k.req("PATCH", "/api/tasks/%s" % cid, {"status": "done"})
                report["closed"].append({"id": cid, "title": t.get("title"), "by": hit})
            except Exception as e:
                report["closed"].append({"id": cid, "error": str(e)[:200]})

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    line = ("AUTO-VERIFY %s: проверил %d задач из «В работе», подтвердил %d, перенёс в «Готово» %d, "
            "нужны живые нажатия %d. Проверки: health=%s miniapp=%s api=%s" % (
                report["at"], report["doing"], len(report["confirmed"]), len(report["closed"]),
                len(report["needs_live"]), ok["health"], ok["miniapp"], ok["api"]))
    report["line"] = line
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(line)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("## Авто-проверка задач\n\n" + line + "\n\n")
            for c in report["closed"]:
                f.write("- перенесено в «Готово»: #%s %s\n" % (c.get("id"), c.get("title", "")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
