#!/usr/bin/env python3
"""GitHub Actions: живая проверка кнопок @TestCreatorBotf_bot в Telegram Web и перенос задач в «Готово».

Вход (env):
  TG_WEB_STATE_FILE  путь к storageState Telegram Web (клонируется из приватного репо botfactory)
  LABELS             метки кнопок через запятую (по умолчанию «Заработок»)
  TASK_IDS           id задач kanopy через запятую, до 10; закрываются после успешной живой проверки
"""
import base64
import gzip
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "plans", "actions-live-report.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_verify as av  # noqa: E402


def main():
    raw = os.environ.get("TG_WEB_STATE", "").strip()
    state_path = os.environ.get("TG_WEB_STATE_FILE", "").strip()
    labels = os.environ.get("LABELS", "").strip() or "Заработок"
    task_ids = [x.strip() for x in os.environ.get("TASK_IDS", "").split(",") if x.strip()][:10]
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
    proc = subprocess.run(["node", os.path.join(ROOT, "tools", "tg_web_check.cjs"), state_file, labels],
                          capture_output=True, text=True, timeout=300)
    line = (proc.stdout or "").strip().splitlines()[-1] if (proc.stdout or "").strip() else "{}"
    try:
        res = json.loads(line)
    except Exception:
        res = {"ok": False, "error": (proc.stderr or proc.stdout or "")[-300:]}
    report["ok"] = bool(res.get("ok"))
    report["checks"] = res.get("checks", [])[:12]
    if res.get("error"):
        report["errors"].append(res["error"])
    if report["ok"] and task_ids == ["auto"]:
        try:
            k = av.Kanopy(); k.login()
            d = k.req("GET", "/api/export")
            all_tasks = d.get("tasks") if isinstance(d, dict) else d
            words = [w.strip().lower() for w in labels.split(",") if w.strip()]
            seen = set()
            for w in words:
                stem = w[:6]
                for t in all_tasks or []:
                    tid = str(t.get("id"))
                    st = str(t.get("status"))
                    title = str(t.get("title", "")).lower()
                    if st not in ("doing", "do") or tid in seen:
                        continue
                    if stem and stem in title:
                        seen.add(tid); task_ids.append(tid)
                    if len(task_ids) >= 10:
                        break
                if len(task_ids) >= 10:
                    break
            if not task_ids:
                report["errors"].append("нет подходящих задач в работе")
        except Exception as e:
            report["errors"].append("kanopy auto: " + str(e)[:200])
    if report["ok"] and task_ids:
        fact = "; ".join("«%s» → %s" % (c.get("label"), (c.get("after") or "").replace("\n", " ")[:90]) for c in report["checks"] if c.get("after"))
        try:
            k = av.Kanopy()
            k.login()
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
