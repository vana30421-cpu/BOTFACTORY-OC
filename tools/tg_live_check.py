#!/usr/bin/env python3
"""Live button check for @TestCreatorBotf_bot from GitHub Actions.

Uses Telethon with a user session (secrets TG_API_ID, TG_API_HASH, TG_SESSION_MAIN).
Sends /start, reads the reply and its inline buttons, presses the first button,
records the answer text, then presses "Назад" when present. Exit 1 on any failure.

Env:
  TG_BOT        bot username, default TestCreatorBotf_bot
  CHECK_LABELS  comma separated button labels to press, default: first button of menu
  REQUIRE_TEXT  substring that must appear in a pressed-button answer (optional)
"""
import asyncio
import os
import sys

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.custom import Message


async def press(client, entity, msg, b):
    """Press an inline button via Message.click (KeyboardInlineButton has no .click()/.data here)."""
    rows = getattr(getattr(msg, "reply_markup", None), "rows", None) or []
    for i, row in enumerate(rows):
        for j, btn in enumerate(row.buttons):
            if btn is b or (getattr(btn, "text", None) == getattr(b, "text", None)):
                return await msg.click(i, j)
    raise RuntimeError("button not found on message: " + str(getattr(b, "text", "")))


def buttons_of(msg: Message):
    if not msg or not msg.reply_markup:
        return []
    out = []
    for row in getattr(msg.reply_markup, "rows", []) or []:
        for b in row.buttons:
            txt = getattr(b, "text", "")
            if txt:
                out.append((txt, b))
    return out


async def main() -> int:
    api_id = os.environ["TG_API_ID"].strip()
    api_hash = os.environ["TG_API_HASH"].strip()
    session = os.environ["TG_SESSION_MAIN"].strip()
    bot = os.environ.get("TG_BOT", "TestCreatorBotf_bot")
    labels = [x.strip() for x in os.environ.get("CHECK_LABELS", "").split(",") if x.strip()]
    require = os.environ.get("REQUIRE_TEXT", "").strip()

    client = TelegramClient(StringSession(session), int(api_id), api_hash)
    await client.connect()
    if not await client.is_user_authorized():
        print("FAIL session not authorized")
        return 1
    entity = await client.get_entity(bot)

    await client.send_message(entity, "/start")
    await asyncio.sleep(3)
    msgs = await client.get_messages(entity, limit=3)
    last = msgs[0] if msgs else None
    if not last:
        print("FAIL no answer to /start")
        return 1
    menu = buttons_of(last)
    print("MENU_BUTTONS", [t for t, _ in menu])
    print("MENU_TEXT", (last.raw_text or "")[:300].replace("\n", " | "))
    if not menu:
        print("FAIL no buttons on menu")
        return 1

    if labels:
        targets = labels
    elif any("Заработок" in t for t, _ in menu):
        targets = [next(t for t, _ in menu if "Заработок" in t)]
    else:
        targets = [menu[0][0]]
    ok = 0
    for label in targets:
        cur = await client.get_messages(entity, limit=1)
        cur = cur[0] if cur else None
        btns = buttons_of(cur)
        pick = None
        for t, b in btns:
            if label.lower() in t.lower():
                pick = (t, b)
                break
        if not pick:
            print("FAIL button not found:", label, "have:", [t for t, _ in btns])
            return 1
        try:
            res = await press(client, entity, cur, pick[1])
        except Exception as e:  # noqa
            print("FAIL click error:", label, repr(e)[:200])
            return 1
        await asyncio.sleep(3)
        m = await client.get_messages(entity, limit=1)
        ans = m[0] if m else None
        if ans is None:
            print("FAIL no message after press:", pick[0])
            return 1
        text = (ans.raw_text or "") if ans else ""
        print("PRESSED", pick[0], "->", text[:200].replace("\n", " | "))
        if not text.strip():
            print("FAIL empty answer after", pick[0])
            return 1
        if require and require.lower() not in text.lower():
            print("FAIL required text missing:", require)
            return 1
        ok += 1
        # return to menu when possible
        back = None
        if ans:
            for t, b in buttons_of(ans):
                if "назад" in t.lower():
                    back = b
                    break
        if back is not None:
            try:
                await press(client, entity, ans, back)
                await asyncio.sleep(2)
            except Exception:
                pass

    print("OK pressed", ok, "buttons")
    try:
        import json, time
        os.makedirs("plans", exist_ok=True)
        with open("plans/live-buttons-report.json", "w") as f:
            json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ok": True, "pressed": targets, "bot": bot}, f, ensure_ascii=False)
    except Exception as _e:
        print("report write failed", repr(_e)[:120])
    await client.disconnect()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
