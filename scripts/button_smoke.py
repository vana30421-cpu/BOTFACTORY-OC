#!/usr/bin/env python3
"""Button Smoke Agent: проверка живости staging @TestCreatorBotf_bot каждые 15 минут."""
import json, os, urllib.request, datetime

URL = os.environ.get("STAGING_URL", "https://creatorbot-test.vana30421.workers.dev/")


def main():
    checked = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 button-smoke"})
        with urllib.request.urlopen(req, timeout=20) as r:
            status = r.status
            body = r.read(200).decode("utf-8", "replace")
        alive = status == 200 and "Worker Alive" in body
        out = {"checked_at": checked, "url": URL, "status": status, "alive": alive, "result": "OK" if alive else "FAIL"}
    except Exception as e:
        out = {"checked_at": checked, "url": URL, "alive": False, "result": "FAIL", "error": str(e)}
    os.makedirs("ai/memory/growth", exist_ok=True)
    with open("ai/memory/growth/button-smoke.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False))
    if out["result"] != "OK":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
