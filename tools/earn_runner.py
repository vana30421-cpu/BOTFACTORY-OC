#!/usr/bin/env python3
"""Выполняет доступные задания-подписки в @TestCreatorBotf_bot (Creator) на одном аккаунте.

Использование: python3 earn_runner.py <session_path|string_file> [limit]
Порядок: Заработок -> Подписки -> Все подписки -> Взять -> Открыть задание (invite-ссылка) ->
вступить через Telethon -> Проверить -> назад в список. Держать 72 ч (отписка потом).
"""
import asyncio, datetime, os, sys, re
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.messages import ImportChatInviteRequest, CheckChatInviteRequest
from telethon.errors import UserAlreadyParticipantError, InviteHashExpiredError, FloodWaitError, ChannelsTooMuchError

def btn_data(b):
    t = b.type
    return getattr(t, 'data', None)

def btn_url(b):
    return getattr(b.type, 'url', None)

def find_btn(m, needle):
    if not m or not m.reply_markup: return None
    for i, r in enumerate(m.reply_markup.rows):
        for j, b in enumerate(r.buttons):
            if needle.lower() in (b.text or '').lower():
                return i, j, b
    return None

async def newmsg(c, e, after, wait=8):
    for _ in range(wait):
        await asyncio.sleep(1.5)
        m = (await c.get_messages(e, limit=1))[0]
        if m.id > after and not m.out: return m
    return (await c.get_messages(e, limit=1))[0]

SUBS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'telegram', 'botfactory_subs.json')

def record_sub(account, provider, title, url, hours=72):
    """Записать подписку для будущих автоотписок (+72 ч)."""
    try:
        data = {"subscriptions": []}
        if os.path.exists(SUBS_PATH):
            data = json.load(open(SUBS_PATH))
        now = datetime.datetime.utcnow()
        data.setdefault("subscriptions", []).append({
            "account": account, "provider": provider, "title": title, "url": url,
            "joined_at": now.isoformat() + "Z",
            "unsub_at": (now + datetime.timedelta(hours=hours)).isoformat() + "Z",
            "unsubscribed_at": None,
        })
        os.makedirs(os.path.dirname(SUBS_PATH), exist_ok=True)
        json.dump(data, open(SUBS_PATH, 'w'), ensure_ascii=False, indent=1)
    except Exception:
        pass

async def press(c, e, m, needle, wait=8):
    f = find_btn(m, needle)
    if not f: return None
    i, j, b = f
    await m.click(i, j)
    return await newmsg(c, e, m.id, wait)

async def join_url(c, url):
    m = re.search(r't\.me/\+([A-Za-z0-9_-]+)', url or '')
    if not m:
        return 'not_invite:' + str(url)
    h = m.group(1)
    try:
        await c(ImportChatInviteRequest(h))
        return 'joined'
    except UserAlreadyParticipantError:
        return 'already'
    except InviteHashExpiredError:
        return 'expired'
    except Exception as ex:
        if type(ex).__name__ == 'InviteRequestSentError':
            return 'requested'
        return 'err:' + type(ex).__name__
    except FloodWaitError as ex:
        return f'flood:{ex.seconds}'

async def run(client, limit=30):
    c = client
    e = await c.get_entity('TestCreatorBotf_bot')
    await c.send_message(e, '/start'); await asyncio.sleep(3)
    m = (await c.get_messages(e, limit=1))[0]
    m = await press(c, e, m, 'Заработок')
    m = await press(c, e, m, 'Подписки')
    m = await press(c, e, m, 'Все подписки')
    done = 0; report = []
    for _ in range(limit):
        f = find_btn(m, 'Взять')
        if not f:
            report.append('no_more_take_buttons')
            break
        i, j, b = f
        await m.click(i, j)
        m2 = await newmsg(c, e, m.id)
        u = find_btn(m2, 'Открыть задание')
        if not u:
            report.append('no_open:' + (m2.message or '')[:80].replace('\n', ' '))
            m = await press(c, e, m2, 'Назад')
            if not m: break
            continue
        url = btn_url(u[2])
        if not re.search(r't\.me/\+[A-Za-z0-9_-]+', url or ''):
            # мини-апп/бот-задание: подписаться через Telethon нельзя — возвращаем в каталог
            m3 = await press(c, e, m2, 'Пропустить задание', wait=8)
            report.append('skip_miniapp:' + str(url)[:60])
            m = m3
            back = await press(c, e, m, 'Все подписки') if m else None
            if not back:
                m = await press(c, e, m, 'Заработок') if m else None
                m = await press(c, e, m, 'Подписки') if m else None
                m = await press(c, e, m, 'Все подписки') if m else None
            else:
                m = back
            if not m: break
            continue
        st = await join_url(c, url)
        m3 = await press(c, e, m2, 'Проверить', wait=10)
        txt = (m3.message or '').replace('\n', ' | ')[:200] if m3 else 'no_msg'
        report.append(f'{st} -> {txt}')
        done += 1
        # назад в список «Все подписки»
        m = m3
        back = await press(c, e, m, 'Все подписки')
        if not back:
            back = await press(c, e, m, 'Назад')
        if not back:
            m = await press(c, e, m, 'Заработок')
            m = await press(c, e, m, 'Подписки')
            m = await press(c, e, m, 'Все подписки')
        else:
            m = back
        if not m: break
    return done, report



async def take_one_from_provider(c, e, m, prov_text, done_report, limit=25):
    """Клик по провайдеру в «Подписки» сразу открывает карточку задания: подписываемся и проверяем."""
    n = 0
    while n < limit:
        mm = await press(c, e, m, prov_text)
        if not mm:
            return n, m
        m = mm
        f = find_btn(m, 'Взять')
        if f:
            await m.click(f[0], f[1])
            m = await newmsg(c, e, m.id)
        u = find_btn(m, 'Открыть задание')
        url = btn_url(u[2]) if u else None
        if url and re.search(r't\.me/\+[A-Za-z0-9_-]+', url):
            st = await join_url(c, url)
            if st == 'requested':
                # канал с подтверждением заявки: подписка не активна, возвращаем задание в каталог
                m3 = await press(c, e, m, 'Пропустить задание', wait=8)
                done_report.append('skip_request:' + str(url)[:60])
                m = m3
            else:
                if st in ('joined', 'already'):
                    record_sub(os.environ.get('EARN_ACCOUNT', '?'), prov_text, '', url)
                m3 = await press(c, e, m, 'Проверить', wait=10)
                done_report.append(f'{st} -> ' + ((m3.message or '').replace('\n', ' | ')[:110] if m3 else 'no_msg'))
                n += 1
                m = m3
        elif url:
            m3 = await press(c, e, m, 'Пропустить задание', wait=8)
            done_report.append('skip_miniapp:' + str(url)[:60])
            m = m3
        else:
            done_report.append('no_open_button')
            return n, m
        if not m:
            return n, m
        back = await press(c, e, m, 'Назад')
        if not back:
            back = await press(c, e, m, 'Заработок')
            back = await press(c, e, back, 'Подписки') if back else None
        if not back:
            return n, m
        m = back
    return n, m


async def run_providers(client, limit=25):
    """Обход провайдеров из меню «Подписки»: клик по провайдеру сразу открывает задание."""
    c = client
    e = await c.get_entity('TestCreatorBotf_bot')
    await c.send_message(e, '/start'); await asyncio.sleep(3)
    m = (await c.get_messages(e, limit=1))[0]
    m = await press(c, e, m, 'Заработок')
    m = await press(c, e, m, 'Подписки')
    if not m or not m.reply_markup: return 0, ['no_subs_menu']
    provs = []
    for r in m.reply_markup.rows:
        for b in r.buttons:
            t = b.text or ''
            if ' · ' in t and 'Задания' not in t and not t.startswith('Все'):
                provs.append(t.split(' · ')[0].strip())
    total = 0; rep = []
    for pv in provs:
        if total >= limit: break
        n, m = await take_one_from_provider(c, e, m, pv, rep, limit=max(1, limit - total))
        total += n
        # всегда заново открываем меню подписок: после «Пропустить»/«Назад» сообщение может потеряться
        m = (await c.get_messages(e, limit=1))[0]
        mm = await press(c, e, m, 'Заработок')
        if mm: m = mm
        mm2 = await press(c, e, m, 'Подписки')
        if mm2: m = mm2
    return total, rep


async def cleanup_taken(client, limit=25):
    """Пропускает взятые задания, где ссылка не invite-канал (мини-апп/бот), чтобы вернуть их в каталог."""
    c = client
    e = await c.get_entity('TestCreatorBotf_bot')
    rep = []; n = 0
    m = (await c.get_messages(e, limit=1))[0]
    m = await press(c, e, m, 'Все подписки') or m
    for k in range(limit):
        # заново открываем список
        lst = await press(c, e, m, 'Все подписки')
        if not lst: break
        m = lst
        btns = [(i, j) for i, r in enumerate(m.reply_markup.rows) for j, b in enumerate(r.buttons) if 'Продолжить' in (b.text or '')] if m.reply_markup else []
        if k >= len(btns): break
        i, j = btns[k]
        await m.click(i, j)
        m2 = await newmsg(c, e, m.id)
        u = find_btn(m2, 'Открыть задание')
        url = btn_url(u[2]) if u else None
        if url and not re.search(r't\.me/\+[A-Za-z0-9_-]+', url):
            m = await press(c, e, m2, 'Пропустить задание', wait=8)
            rep.append('skip:' + str(url)[:60]); n += 1
        else:
            m = await press(c, e, m2, 'Назад')
            rep.append('keep:' + str(url)[:60])
        if not m: break
    return n, rep


async def main():
    src = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else ''
    limit = int(mode) if mode.isdigit() else (int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 12)
    api_id = int(os.environ['TG_API_ID']); api_hash = os.environ['TG_API_HASH']
    if os.path.isfile(src) and open(src).read().strip().startswith('1'):
        c = TelegramClient(StringSession(open(src).read().strip()), api_id, api_hash)
    else:
        c = TelegramClient(src, api_id, api_hash)
    await c.connect()
    me = await c.get_me()
    print('account:', me.id, me.username, me.first_name, 'auth:', await c.is_user_authorized())
    if mode == 'providers':
        n, rep = await run_providers(c, limit)
        print('DONE', n)
        for r in rep: print(' -', r)
        await c.disconnect(); return
    if mode == 'cleanup':
        n, rep = await cleanup_taken(c)
        print('SKIPPED', n)
        for r in rep: print(' -', r)
        await c.disconnect(); return
    done, rep = await run(c, limit)
    print('DONE', done)
    for r in rep: print(' -', r)
    await c.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
