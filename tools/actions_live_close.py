#!/usr/bin/env python3
"""GitHub Actions: живая проверка кнопок @TestCreatorBotf_bot в Telegram Web и перенос задачи в «Готово».

Вход (env):
  TG_WEB_STATE  base64(gzip(json storageState Telegram Web)) — секрет репозитория
  LABEL         текст кнопки для нажатия (необязательно)
  TASK_ID       id задачи kanopy в «В работе», которую закрыть после успешной проверки (необязательно)

Шаги:
  1. Разворачивает storageState во временный файл.
  2. node tools/tg_web_check.cjs <state> [LABEL] — открывает Telegram Web, жмёт /start, читает экран,
     нажимает кнопку, читает новый экран.
  3. Если экран изменился и задан TASK_ID — PATCH /api/tasks/<id> status=done + комментарий с фактом.
  4. Пишет plans/actions-live-report.json.
"""
import base64
import gzip
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "plans", "actions-live-report.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_verify as av  # noqa: E402


def main():
    raw = os.environ.get("TG_WEB_STATE", "").strip()
    state_path = os.environ.get("TG_WEB_STATE_FILE", "").strip()
    label = os.environ.get("LABEL", "").strip() or "\U0001f4b0 \u0417\u0430\u0440\u0430\u0431\u043e\u0442\u043e\u043a"
    task_id = os.environ.get("TASK_ID", "").strip() or "39"
    report = {"at": int(__import__("time").time()), "ok": False, "pressed": "", "closed": None}
    state_file = os.path.join(tempfile.gettempdir(), "tg_web_state.json")
    if raw:
        with open(state_file, "wb") as f:
            f.write(gzip.decompress(base64.b64decode(raw)))
    elif state_path and os.path.exists(state_path):
        with open(state_path, "rb") as src, open(state_file, "wb") as dst:
            dst.write(src.read())
    else:
        report["error"] = "нет сессии Telegram Web (TG_WEB_STATE или TG_WEB_STATE_FILE)"
        json.dump(report, open(REPORT, "w"), ensure_ascii=False, indent=1)
        print(json.dumps(report, ensure_ascii=False))
        return 1
    proc = subprocess.run(["node", os.path.join(ROOT, "tools", "tg_web_check.cjs"), state_file, label],
                          capture_output=True, text=True, timeout=180)
    line = (proc.stdout or "").strip().splitlines()[-1] if (proc.stdout or "").strip() else "{}"
    try:
        res = json.loads(line)
    except Exception:
        res = {"ok": False, "error": (proc.stderr or proc.stdout or "")[:300]}
    report.update({"ok": bool(res.get("ok")), "pressed": res.get("pressed", ""),
                   "screen": (res.get("screen") or "")[:200], "after": (res.get("after") or "")[:200],
                   "error": res.get("error", "")})
    if report["ok"] and task_id:
        try:
            k = av.Kanopy()
            k.login()
            k.req("PATCH", "/api/tasks/%s" % task_id, {"status": "done"})
            k.req("POST", "/api/tasks/%s/comments" % task_id, {
                "body": "Actions live-check %s: в Telegram Web нажата кнопка «%s», экран сменился на: %s" % (
                    __import__("time").strftime("%Y-%m-%d %H:%M UTC", __import__("time").gmtime()),
                    report["pressed"], report["after"][:150]),
            })
            report["closed"] = task_id
        except Exception as e:
            report["close_error"] = str(e)[:200]
    json.dump(report, open(REPORT, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
