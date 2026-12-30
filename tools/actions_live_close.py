#!/usr/bin/env python3
"""GitHub Actions: живая проверка кнопок @TestCreatorBotf_bot в Telegram Web и перенос задач в «Готово».

Вход (env):
  TG_WEB_STATE_FILE  путь к storageState Telegram Web (клонируется из приватного репо botfactory)
  TASK_IDS           id задач через запятую, до 10; или "auto" — сам берёт до 10 задач «В работе»,
                     заходит в их раздел и экран и закрывает только те, чей экран реально открылся.
"""
import base64
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "plans", "actions-live-report.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_verify as av  # noqa: E402

BUTTON = {"Кабинет": "Мой кабинет", "Боты": "Мои боты", "Мой кабинет": "Мой кабинет", "Мои боты": "Мои боты"}
SECTIONS = ["Заработок", "Кабинет", "Продвижение", "Информация", "Боты", "Мой кабинет", "Мои боты"]


def target_of(title):
    """Задача -> цель проверки: (цель, раздел-кнопка, экран) или None."""
    t = (title or "").strip()
    m = re.match(r"^(Заработок|Кабинет|Продвижение|Информация|Боты|Мой кабинет|Мои боты)\s*:\s*(.*)$", t)
    if not m:
        return None
    sec, rest = m.group(1), m.group(2)
    sub = ""
    q = re.match(r"^экран\s*«([^»]+)»", rest)
    if q:
        sub = q.group(1).strip()
    return sec, sub


def main():
    raw = os.environ.get("TG_WEB_STATE", "").strip()
    state_path = os.environ.get("TG_WEB_STATE_FILE", "").strip()
    labels = os.environ.get("LABELS", "").strip()
    task_ids = [x.strip() for x in os.environ.get("TASK_IDS", "").split(",") if x.strip()][:10]
    auto = task_ids == ["auto"]
    report = {"at": int(time.time()), "ok": False, "checks": [], "closed": [], "errors": []}
    state_file = os.path.join(tempfile.gettempdir(), "tg_web_state.json")
    if raw:
        with open(state_file, "wb") as f:
            f.write(gzip.decompress(base64.b64decode(raw)))
    elif state_path and os.path.exists(state_path):
        with open(state_path, "rb") as src, open(state_file, "wb") as dst:
            dst.write(src.read())
    else:
        report["errors"].append("нет сессии Telegram Web")
        json.dump(report, open(REPORT, "w"), ensure_ascii=False, indent=1)
        print(json.dumps(report, ensure_ascii=False))
        return 1

    pairs = []  # цели проверки (section, sub), только уникальные экраны
    auto_cand = []
    if auto:
        try:
            k = av.Kanopy(); k.login()
            tasks = k.req("GET", "/api/export").get("tasks", [])
            auto_cand = [t for t in tasks if t.get("status") in ("doing", "do") and not t.get("archived")]
            auto_cand.sort(key=lambda t: (t.get("priority") or 9, t.get("id")))
            # карта экранов: какие кнопки реально есть в каждом разделе бота
            screens = {}
            try:
                cp = subprocess.run(["node", os.path.join(ROOT, "tools", "tg_web_check.cjs"), state_file, "__crawl"],
                                    capture_output=True, text=True, timeout=300)
                cl = (cp.stdout or "").strip().splitlines()[-1] if (cp.stdout or "").strip() else "{}"
                screens = json.loads(cl).get("map") or {}
                json.dump(screens, open(os.path.join(ROOT, "plans", "bot-screens.json"), "w"), ensure_ascii=False, indent=1)
            except Exception as e:
                report["errors"].append("crawl: " + str(e)[:160])
            report["screens_known"] = len(screens)
            missing = []
            seen_screen = set()
            for t in auto_cand:
                tg = target_of(t.get("title", ""))
                if not tg:
                    continue
                sec, sub = tg
                key = BUTTON.get(sec, sec)
                known = screens.get(key) if screens else None
                if screens and known is None:
                    continue
                if sub and known is not None and sub not in (known.get("buttons") or []):
                    if t.get("id") not in missing:
                        missing.append(str(t.get("id")))
                    continue
                if (sec, sub) in seen_screen:
                    continue
                seen_screen.add((sec, sub))
                pairs.append(("", sec, sub))
                if len(pairs) >= 6:
                    break
            if missing:
                report["missing_screens"] = len(missing)
            targets = [(BUTTON.get(sec, sec) + ":" + sub) if sub else BUTTON.get(sec, sec) for _, sec, sub in pairs]
            labels = ",".join(targets)
            report["targets"] = targets
        except Exception as e:
            report["errors"].append("kanopy auto: " + str(e)[:200])
    if not labels and not pairs:
        labels = "Заработок"
    if not pairs:
        pairs = [("", l.split(":")[0], l.split(":")[1] if ":" in l else "") for l in labels.split(",")]

    proc = subprocess.run(["node", os.path.join(ROOT, "tools", "tg_web_check.cjs"), state_file, labels],
                          capture_output=True, text=True, timeout=480)
    line = (proc.stdout or "").strip().splitlines()[-1] if (proc.stdout or "").strip() else "{}"
    try:
        res = json.loads(line)
    except Exception:
        res = {"ok": False, "error": (proc.stderr or proc.stdout or "")[-300:]}
    report["ok"] = bool(res.get("ok"))
    report["checks"] = res.get("checks", [])[:12]
    if res.get("error"):
        report["errors"].append(res["error"] + (" | debug: " + "; ".join(str(x) for x in res.get("debug", [])[:12]) if res.get("debug") else ""))
    if res.get("debug"):
        report["debug"] = res.get("debug")[:40]

    if auto:
        good = {}
        for c in res.get("checks", []):
            if c.get("ok"):
                good[c.get("label")] = c.get("after", "")
        close = []
        for t in auto_cand:
            tg = target_of(t.get("title", ""))
            if not tg:
                continue
            sec, sub = tg
            tgt = (BUTTON.get(sec, sec) + ":" + sub) if sub else BUTTON.get(sec, sec)
            if tgt in good:
                close.append((str(t.get("id")), tgt, good[tgt]))
            if len(close) >= 20:
                break
        if close:
            fact = "; ".join("«%s» → %s" % (tgt, after.replace("\n", " ")[:90]) for _, tgt, after in close[:4])
            try:
                k = av.Kanopy(); k.login()
                for tid, tgt, after in close:
                    try:
                        k.req("PATCH", "/api/tasks/%s" % tid, {"status": "done"})
                        k.req("POST", "/api/tasks/%s/comments" % tid, {
                            "body": "Actions live-check %s UTC: экран открыт живьём в Telegram Web (%s). Проверено: %s" % (
                                time.strftime("%Y-%m-%d %H:%M", time.gmtime()), tgt, after.replace("\n", " ")[:300]),
                        })
                        report["closed"].append(tid)
                    except Exception as e:
                        report["errors"].append("kanopy %s: %s" % (tid, str(e)[:120]))
            except Exception as e:
                report["errors"].append("kanopy: " + str(e)[:200])
    elif report["ok"] and task_ids:
        fact = "; ".join("«%s» → %s" % (c.get("label"), (c.get("after") or "").replace("\n", " ")[:90]) for c in report["checks"] if c.get("ok"))
        try:
            k = av.Kanopy(); k.login()
            for tid in task_ids:
                k.req("PATCH", "/api/tasks/%s" % tid, {"status": "done"})
                k.req("POST", "/api/tasks/%s/comments" % tid, {
                    "body": "Actions live-check %s UTC: живое нажатие в Telegram Web пройдено. Проверено: %s" % (
                        time.strftime("%Y-%m-%d %H:%M", time.gmtime()), fact[:400]),
                })
                report["closed"].append(tid)
        except Exception as e:
            report["errors"].append("kanopy: " + str(e)[:200])

    json.dump(report, open(REPORT, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"ok": report["ok"], "checks": len(report["checks"]), "closed": report["closed"], "errors": report["errors"]}, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
