#!/usr/bin/env python3
"""Проверка новых заданий каждые 5 минут (GitHub Actions, MTProto).

Заходит в @TestCreatorBotf_bot («💰 Заработок») и @Exchange_BotFactoryBot
на аккаунтах: основной, «Саня», «Владимир» (если заданы сессии
TG_SESSION_MAIN, TG_SESSION_SANYA, TG_SESSION_VLADIMIR).

Пишет plans/new-tasks-watch.json: по каждому аккаунту — доступные задания,
новые задания по сравнению с прошлым запуском и список провайдеров.
Никого не подписывает, деньги не трогает. Только читает экраны.
"""
import asyncio
import json
import os
import re
import time

from telethon import TelegramClient
from telethon.sessions import StringSession

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "plans", "new-tasks-watch.json")
ACCOUNTS = [
    ("main", "TG_SESSION_MAIN"),
    ("sanya", "TG_SESSION_SANYA"),
    ("vladimir", "TG_SESSION_VLADIMIR"),
]


def flat_buttons(msg):
    rows = getattr(getattr(msg, "reply_markup", None), "rows", None) or []
    out = []
    for i, row in enumerate(rows):
        for j, b in enumerate(row.buttons):
            txt = getattr(b, "text", "") or ""
            if txt:
                out.append((i, j, txt))
    return out


async def latest_bot(client, entity, after_id=0, tries=8):
    for _ in range(tries):
        await asyncio.sleep(1.5)
        msgs = await client.get_messages(entity, limit=3)
        for m in msgs:
            if not m.out and m.id > after_id and m.reply_markup:
                return m
    return None


async def press(client, entity, msg, needle):
    for i, j, txt in flat_buttons(msg):
        if needle.lower() in txt.lower():
            await msg.click(i, j)
            return await latest_bot(client, entity, after_id=msg.id)
    return None


async def check_creator(client, entity):
    await client.send_message(entity, "/start")
    m = await latest_bot(client, entity, after_id=0, tries=6)
    if not m:
        return {"ok": False, "error": "нет ответа на /start"}
    earn = await press(client, entity, m, "Заработок")
    text = (earn.message if earn else "") or ""
    avail = re.search(r"Заданий доступно сейчас:\s*(\d+)", text)
    provs = dict(re.findall(r"([A-Za-zА-Яа-яЁё]+)\s*—\s*(\d+)", text))
    buttons = [t for _, _, t in flat_buttons(earn)] if earn else []
    return {
        "ok": True,
        "available": int(avail.group(1)) if avail else None,
        "providers": provs,
        "buttons": buttons[:12],
        "text": text[:300],
    }


async def check_exchange(client, entity):
    await client.send_message(entity, "/start")
    m = await latest_bot(client, entity, after_id=0, tries=6)
    if not m:
        return {"ok": False, "error": "нет ответа на /start"}
    buttons = [t for _, _, t in flat_buttons(m)]
    if buttons and len(buttons) == 1 and "назад" in buttons[0].lower():
        back = await press(client, entity, m, "Назад")
        if back:
            m = back
            buttons = [t for _, _, t in flat_buttons(m)]
    text = (m.message or "")[:300]
    has_tasks = any(("задани" in b.lower() or "подписк" in b.lower() or "реклам" in b.lower()) for b in buttons)
    return {"ok": True, "buttons": buttons, "has_tasks_button": has_tasks, "text": text}


async def check_account(name, api_id, api_hash, session, prev):
    client = TelegramClient(StringSession(session), int(api_id), api_hash)
    await client.connect()
    res = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "account": name}
    try:
        creator = await client.get_entity("TestCreatorBotf_bot")
        res["creator"] = await check_creator(client, creator)
        exchange = await client.get_entity("Exchange_BotFactoryBot")
        res["exchange"] = await check_exchange(client, exchange)
    except Exception as e:
        res["ok"] = False
        res["error"] = repr(e)[:200]
    finally:
        await client.disconnect()
    key = "creator"
    if res.get(key, {}).get("ok"):
        cur = res[key].get("providers") or {}
        old = (((prev or {}).get(name) or {}).get(key) or {}).get("providers") or {}
        new = {k: v for k, v in cur.items() if int(v or 0) > int(old.get(k, 0) or 0)}
        res[key]["new"] = new
        res[key]["is_new"] = bool(new)
    return res


async def main():
    api_id = os.environ.get("TG_API_ID", "").strip()
    api_hash = os.environ.get("TG_API_HASH", "").strip()
    prev = {}
    if os.path.exists(OUT):
        try:
            with open(OUT) as f:
                prev = json.load(f)
        except Exception:
            prev = {}
    report = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "accounts": {}, "skipped": []}
    if not api_id or not api_hash:
        report["error"] = "нет TG_API_ID/TG_API_HASH"
    else:
        for name, envkey in ACCOUNTS:
            session = os.environ.get(envkey, "").strip()
            if not session:
                report["skipped"].append({"account": name, "reason": "нет секрета " + envkey})
                continue
            r = await check_account(name, api_id, api_hash, session, prev.get("accounts") or {})
            report["accounts"][name] = r
    report["new_found"] = [
        {"account": name, **{k: v for k, v in (acc.get("creator") or {}).get("new", {}).items()}}
        for name, acc in report["accounts"].items()
        if (acc.get("creator") or {}).get("is_new")
    ]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print("NEW-TASKS-WATCH", report["at"], "аккаунтов:", len(report["accounts"]),
          "пропущено:", len(report["skipped"]), "новые задания:", report["new_found"])
    return 0


if __name__ == "__main__":
    sys_rc = 0
    try:
        sys_rc = asyncio.run(main())
    except Exception as e:
        print("NEW-TASKS-WATCH FAIL", repr(e)[:300])
        sys_rc = 1
    raise SystemExit(sys_rc)
