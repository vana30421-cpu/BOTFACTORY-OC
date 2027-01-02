#!/usr/bin/env python3
"""Поиск клиентов (мелкие заказы) для Егора.

Источники: FL.ru RSS, freelance.ru HTML, Telegram-каналы (t.me/s), GitHub issues.
Без ключей и платных API. Результат: plans/client-leads.json (все актуальные)
и plans/client-leads-new.json (свежие новые за прогон).
"""
import datetime
import email.utils
import html as htmlmod
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANS = os.path.join(ROOT, "plans")
LEADS_PATH = os.path.join(PLANS, "client-leads.json")
NEW_PATH = os.path.join(PLANS, "client-leads-new.json")
STATUS_PATH = os.path.join(PLANS, "client-leads-status.json")

UTC = datetime.timezone.utc
STALE_MINUTES = 24 * 60  # старше суток убираем из базы

KEYWORDS = [
    "бот", "telegram-бот", "telegram бот", "автоматизация", "скрипт", "парсер",
    "мини-апп", "mini app", "приложение", "сайт", "интеграция", "ии",
    "нейросеть", "чат-бот", "api", "бота", "miniapp", "mini-app",
]

SMALL_HINTS = [
    "прост", "небольш", "быстро", "частник", "малый", "один", "одна", "одно",
    "нужен", "нужна", "сделать", "помочь", "коротк", "маленьк", "небольшой",
    "бюджет", "до ", "от 0",
]

BIG_HINTS = [
    "компания", "enterprise", "крупный", "штат", "большой объём", "долгосроч",
    "постоянн", "от 50000", "от 100000",
]

TG_CHANNELS = [
    "kwork_orders", "zakazy_freelance", "freelance_zakazy",
    "zakazy_it", "it_zakazy", "udalenka_zakazy",
]

SKIPPED = []  # list of (name, reason)
PROMO_SKIPPED = 0
NON_ORDER_SKIPPED = 0
TG_TAKEN = 0
TG_DROPPED_DATE = 0

PROMO_SIGNS = [
    "перейти к боту", "попробуйте бота", "подпишись", "наш канал",
    "реклама", "заходи в бота", "ссылка здесь", "перейти в бота",
    "попробуй", "подписывайся", "рекламный", "перейти по ссылке",
    "жми", "переходи в бота", "жми сюда", "жми по ссылке",
]

ORDER_SIGNS = [
    "нужно", "нужен", "нужна", "ищу исполнителя", "требуется",
    "сделать", "создать", "разработать", "доработать", "заказ", "ищу",
    "нужно сделать", "нужен бот", "нужен сайт",
]


def is_promo(title, text):
    low = ((title or "") + " " + (text or "")).lower()
    return any(w in low for w in PROMO_SIGNS)


def has_order_sign(title, text, budget):
    if budget is not None:
        return True
    blob = (title or "") + " " + (text or "")
    if "₽" in blob or "руб" in blob.lower() or "р." in blob.lower():
        return True
    low = blob.lower()
    return any(w in low for w in ORDER_SIGNS)


def now_utc():
    return datetime.datetime.now(UTC)


def now_iso():
    return now_utc().isoformat()


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def tag(text, name):
    m = re.search(r"<" + name + r"[^>]*>(.*?)</" + name + r">", text, re.S | re.I)
    if not m:
        return ""
    v = m.group(1)
    v = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", v, flags=re.S)
    return htmlmod.unescape(v.strip())


def parse_budget(text):
    t = text or ""
    m = re.search(r"(\d[\d\s]{0,10})\s*(?:₽|руб|RUB|р\.)", t, re.I)
    if m:
        try:
            return int(re.sub(r"\s", "", m.group(1)))
        except ValueError:
            pass
    m = re.search(r"от\s*(\d[\d\s]*)\s*до\s*(\d[\d\s]*)", t, re.I)
    if m:
        try:
            return int(re.sub(r"\s", "", m.group(2)))
        except ValueError:
            pass
    m = re.search(r"бюджет\D{0,12}(\d[\d\s]*)", t, re.I)
    if m:
        try:
            return int(re.sub(r"\s", "", m.group(1)))
        except ValueError:
            pass
    return None


def score_lead(title, text, budget):
    s = (title or "") + " " + (text or "")
    low = s.lower()
    matched = [kw for kw in KEYWORDS if kw in low]
    order_hits = [w for w in ORDER_SIGNS if w in low]
    if "₽" in s or "руб" in low:
        order_hits = order_hits or ["₽"]
    score = 0
    if matched:
        score += min(40, len(matched) * 8)
    else:
        score += 5
    small_hits = [h for h in SMALL_HINTS if h in low]
    score += min(20, len(small_hits) * 4)
    big_hits = [h for h in BIG_HINTS if h in low]
    score -= min(30, len(big_hits) * 10)
    if budget is None:
        score += 10
        budget_note = "бюджет не указан"
    elif budget <= 5000:
        score += 15
        budget_note = "небольшой бюджет"
    elif budget <= 20000:
        score += 5
        budget_note = "средний бюджет"
    else:
        score -= 15
        budget_note = "крупный бюджет"
    if len(text or "") < 250:
        score += 5
    if not order_hits:
        score = min(score, 20)
    score = max(0, min(100, score))
    parts = []
    if matched:
        parts.append("ключевые слова: " + ", ".join(matched[:4]))
    parts.append(budget_note)
    if small_hits:
        parts.append("мелкий клиент (" + ", ".join(small_hits[:2]) + ")")
    if big_hits:
        parts.append("крупный клиент (" + ", ".join(big_hits[:2]) + ")")
    if score >= 40:
        reason = "Подходит: " + "; ".join(parts)
    else:
        reason = "Низкая оценка: " + "; ".join(parts)
    return score, reason


def to_dt(val):
    if val is None:
        return None
    if isinstance(val, datetime.datetime):
        if val.tzinfo is None:
            return val.replace(tzinfo=UTC)
        return val.astimezone(UTC)
    if isinstance(val, str):
        s = val.strip()
        if not s:
            return None
        try:
            dt = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=UTC)
            return dt.astimezone(UTC)
        except ValueError:
            return None
    return None


MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    "янв": 1, "фев": 2, "мар": 3, "апр": 4, "май": 5, "июн": 6,
    "июл": 7, "авг": 8, "сен": 9, "окт": 10, "ноя": 11, "дек": 12,
}


def parse_tg_date(block):
    """Разобрать дату поста из блока t.me/s.

    Сначала datetime-атрибут, затем видимый текст (время без дня = сегодня по МСК,
    «вчера» = минус сутки, «Jan 1» = текущий год).
    """
    # 1) datetime attribute
    tm = re.search(r'datetime="([^"]+)"', block)
    if tm:
        dt = to_dt(tm.group(1))
        if dt is not None:
            return dt
    # 2) visible text fallback
    vis_m = re.search(r'tgme_widget_message_date[^>]*>(.*?)</a>', block, re.S)
    vis = ""
    if vis_m:
        vis = re.sub(r"<[^>]+>", " ", vis_m.group(1)).strip().lower()
    now = now_utc()
    msk = now.astimezone(datetime.timezone(datetime.timedelta(hours=3)))
    # вчера
    if "вчера" in vis or "yesterday" in vis:
        base = (now - datetime.timedelta(days=1)).date()
        time_m = re.search(r"(\d{1,2}):(\d{2})", vis)
        hh = int(time_m.group(1)) if time_m else 0
        mm = int(time_m.group(2)) if time_m else 0
        dt = datetime.datetime(base.year, base.month, base.day, hh, mm, tzinfo=datetime.timezone(datetime.timedelta(hours=3)))
        return dt.astimezone(UTC)
    # время без дня: HH:MM -> сегодня по МСК
    time_m = re.search(r"^(\d{1,2}):(\d{2})$", vis)
    if time_m:
        hh = int(time_m.group(1)); mm = int(time_m.group(2))
        dt = datetime.datetime(msk.year, msk.month, msk.day, hh, mm, tzinfo=datetime.timezone(datetime.timedelta(hours=3)))
        return dt.astimezone(UTC)
    # месяц + день: "jan 1" / "1 jan" / "янв 1"
    mon_m = re.search(r"([a-zа-яё]{3,})\.?\s*(\d{1,2})", vis)
    if not mon_m:
        mon_m = re.search(r"(\d{1,2})\s*([a-zа-яё]{3,})", vis)
    if mon_m:
        # determine which group is month
        g1, g2 = mon_m.group(1), mon_m.group(2)
        if g1.isdigit():
            day = int(g1); mon_str = g2
        else:
            day = int(g2); mon_str = g1
        mon_key = mon_str[:3].lower()
        month = MONTHS.get(mon_key)
        if month:
            year = now.year
            # если месяц больше текущего — прошлый год
            if month > now.month:
                year = now.year - 1
            try:
                dt = datetime.datetime(year, month, day, 0, 0, tzinfo=UTC)
                return dt
            except ValueError:
                pass
    # fallback: now
    return now


def competitor_note_for(age_min):
    if age_min <= 30:
        return "свежий пост, откликнуться ещё никто не успел"
    if age_min <= 60:
        return "свежий пост (менее часа), откликов ещё мало"
    return "возможны отклики"


def make_lead(id_, title, source, url, budget, text, published_at=None):
    score, reason = score_lead(title, text, budget)
    dt = to_dt(published_at)
    if dt is None:
        age = 0
        pa_iso = None
    else:
        age = int(round((now_utc() - dt).total_seconds() / 60.0))
        if age < 0:
            age = 0
        pa_iso = dt.isoformat()
    return {
        "id": id_,
        "title": (title or "").strip()[:200],
        "source": source,
        "url": url,
        "budget": budget,
        "time": now_iso(),
        "published_at": pa_iso,
        "fresh": age,
        "competitor_note": competitor_note_for(age),
        "score": score,
        "reason": reason,
        "text": (text or "").strip()[:500],
    }


# ---------- sources ----------

def fetch_fl_ru():
    out = []
    try:
        xml = fetch("https://www.fl.ru/rss/projects.xml")
    except Exception as e:
        SKIPPED.append(("FL.ru", "ошибка запроса: " + str(e)[:120]))
        return out
    items = re.findall(r"<item>(.*?)</item>", xml, re.S)
    for it in items:
        title = tag(it, "title")
        link = tag(it, "link")
        desc = tag(it, "description")
        low = (title + " " + desc).lower()
        if any(w in low for w in ["закрыт", "архив", "отмен", "истёк", "закрыта", "выполнен"]):
            continue
        budget = parse_budget(title + " " + desc)
        global PROMO_SKIPPED, NON_ORDER_SKIPPED
        if is_promo(title, desc):
            PROMO_SKIPPED += 1
            continue
        if not has_order_sign(title, desc, budget):
            NON_ORDER_SKIPPED += 1
            continue
        pub = tag(it, "pubDate")
        published_at = None
        if pub:
            try:
                published_at = email.utils.parsedate_to_datetime(pub)
            except Exception:
                published_at = None
        budget = parse_budget(title + " " + desc)
        lead = make_lead(
            "fl_" + link.rsplit("/", 1)[-1].replace(".html", ""),
            title, "FL.ru", link, budget, desc, published_at=published_at)
        if (lead.get("fresh") or 0) > STALE_MINUTES:
            continue
        out.append(lead)
    return out


def fetch_freelance_ru():
    out = []
    try:
        page = fetch("https://freelance.ru/projects/")
    except Exception as e:
        SKIPPED.append(("Freelance.ru", "ошибка запроса: " + str(e)[:120]))
        return out
    seen = set()
    links = re.findall(r'href="(/task/view/(\d+))"', page)
    for path, tid in links:
        if tid in seen:
            continue
        seen.add(tid)
        task_url = "https://freelance.ru" + path
        try:
            tpage = fetch(task_url)
        except Exception:
            tpage = ""
        tm = re.search(r"<title>(.*?)</title>", tpage, re.S | re.I)
        title = htmlmod.unescape(tm.group(1).split("#")[0].strip()) if tm else "Задание " + tid
        dm = re.search(r'<meta name="description" content="(.*?)"', tpage, re.S | re.I)
        desc = htmlmod.unescape(dm.group(1)) if dm else ""
        low = (title + " " + desc).lower()
        if any(w in low for w in ["закрыт", "архив", "отмен", "истёк", "выполнен"]):
            continue
        budget = parse_budget(title + " " + desc)
        global PROMO_SKIPPED, NON_ORDER_SKIPPED
        if is_promo(title, desc):
            PROMO_SKIPPED += 1
            continue
        if not has_order_sign(title, desc, budget):
            NON_ORDER_SKIPPED += 1
            continue
        published_at = None
        dtm = re.search(r'datetime="([^"]+)"', tpage)
        if dtm:
            try:
                published_at = datetime.datetime.fromisoformat(dtm.group(1).replace("Z", "+00:00"))
            except Exception:
                published_at = None
        if published_at is None:
            # title="2 янв. 2027 г., 08:00:41"
            tm_title = re.search(r'title="(\d{1,2})\s+([а-яёa-z]+)\.?\s+(\d{4})\s*г?\.?,?\s*(\d{1,2}):(\d{2}):(\d{2})"', tpage, re.I)
            if tm_title:
                day = int(tm_title.group(1)); year = int(tm_title.group(3))
                mon_str = tm_title.group(2).lower().rstrip('.')
                mon_map = {"янв":1,"фев":2,"мар":3,"апр":4,"май":5,"июн":6,"июл":7,"авг":8,"сен":9,"окт":10,"ноя":11,"дек":12,
                           "jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,"jul":7,"aug":8,"sep":9,"oct":10,"nov":11,"dec":12}
                mon = mon_map.get(mon_str[:3])
                if mon:
                    try:
                        published_at = datetime.datetime(year, mon, day, int(tm_title.group(4)), int(tm_title.group(5)), int(tm_title.group(6)), tzinfo=UTC)
                    except ValueError:
                        published_at = None
            # fallback: дата в тексте страницы
            dm2 = re.search(r'(\d{1,2})[\.\s](\d{1,2})[\.\s](\d{4})', tpage)
            if dm2:
                try:
                    published_at = datetime.datetime(int(dm2.group(3)), int(dm2.group(2)), int(dm2.group(1)), tzinfo=UTC)
                except ValueError:
                    published_at = None
            if published_at is None:
                # месяц словом
                mm = re.search(r'(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря|january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{4})', tpage, re.I)
                if mm:
                    mon_map = {"января":1,"февраля":2,"марта":3,"апреля":4,"мая":5,"июня":6,"июля":7,"августа":8,"сентября":9,"октября":10,"ноября":11,"декабря":12}
                    mon = mon_map.get(mm.group(2).lower())
                    if mon:
                        try:
                            published_at = datetime.datetime(int(mm.group(3)), mon, int(mm.group(1)), tzinfo=UTC)
                        except ValueError:
                            published_at = None
        budget = parse_budget(title + " " + desc)
        lead = make_lead("freelance_ru_" + tid, title, "Freelance.ru", task_url, budget, desc, published_at=published_at)
        if (lead.get("fresh") or 0) > STALE_MINUTES:
            continue
        out.append(lead)
    return out


def fetch_telegram():
    out = []
    for ch in TG_CHANNELS:
        url = "https://t.me/s/" + ch
        try:
            raw = fetch(url)
        except Exception as e:
            SKIPPED.append(("Telegram " + ch, "ошибка запроса: " + str(e)[:120]))
            continue
        positions = [(m.start(), m.group(1)) for m in re.finditer(r'data-post="([^"]+)"', raw)]
        if not positions:
            SKIPPED.append(("Telegram " + ch, "нет сообщений или разметка изменилась"))
            continue
        parsed_any = False
        fresh_found = False
        for i, (pos, post_id) in enumerate(positions):
            end = positions[i + 1][0] if i + 1 < len(positions) else len(raw)
            block = raw[pos:end]
            txt_m = re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', block, re.S)
            if not txt_m:
                continue
            txt = htmlmod.unescape(re.sub(r"<[^>]+>", " ", txt_m.group(1))).strip()
            if not txt or len(txt) < 15:
                continue
            parsed_any = True
            published_at = parse_tg_date(block)
            title = txt.split("\n")[0].strip()[:120]
            if len(title) < 8:
                title = txt[:80].strip()
            budget = parse_budget(txt)
            global PROMO_SKIPPED, NON_ORDER_SKIPPED, TG_TAKEN, TG_DROPPED_DATE
            if is_promo(title, txt):
                PROMO_SKIPPED += 1
                continue
            if not has_order_sign(title, txt, budget):
                NON_ORDER_SKIPPED += 1
                continue
            lead = make_lead(
                "tg_" + post_id.replace("/", "_"),
                title, "Telegram " + ch,
                "https://t.me/" + post_id, budget, txt, published_at=published_at)
            # Telegram: только свежие (<=60 мин) — без конкурентов
            if (lead.get("fresh") or 0) > 60:
                TG_DROPPED_DATE += 1
                continue
            TG_TAKEN += 1
            fresh_found = True
            out.append(lead)
        if not parsed_any:
            SKIPPED.append(("Telegram " + ch, "нет сообщений или разметка изменилась"))
        # если parsed_any но свежих нет — не помечаем skipped, просто пусто
    return out


def fetch_github():
    out = []
    seen = set()
    queries = ["telegram bot", "automation script", "parser", "mini app", "chat bot"]
    for q in queries:
        url = "https://api.github.com/search/issues?q=" + urllib.parse.quote(
            'label:"help wanted" ' + q) + "&per_page=8&sort=updated"
        try:
            data = fetch_json(url)
        except Exception as e:
            SKIPPED.append(("GitHub issues", "ошибка запроса: " + str(e)[:120]))
            continue
        for it in data.get("items", []):
            iid = str(it.get("id"))
            if iid in seen:
                continue
            seen.add(iid)
            title = it.get("title") or ""
            body = it.get("body") or ""
            text = (title + " " + body)[:1200]
            low = text.lower()
            if not any(kw in low for kw in KEYWORDS):
                continue
            global PROMO_SKIPPED, NON_ORDER_SKIPPED
            if is_promo(title, body):
                PROMO_SKIPPED += 1
                continue
            if not has_order_sign(title, body, None):
                NON_ORDER_SKIPPED += 1
                continue
            published_at = it.get("created_at") or it.get("updated_at")
            lead = make_lead(
                "gh_" + iid, title, "GitHub issues",
                it.get("html_url"), None, text, published_at=published_at)
            if (lead.get("fresh") or 0) > STALE_MINUTES:
                continue
            out.append(lead)
    return out


def fetch_kwork():
    SKIPPED.append(("Kwork", "проекты рендерятся через JS, без авторизации не отдаёт данные"))
    return []


def fetch_youdo():
    try:
        fetch("https://youdo.com/")
    except Exception as e:
        SKIPPED.append(("YouDo", "доступ запрещён (HTTP 403)"))
        return []
    SKIPPED.append(("YouDo", "не отдаёт список заданий без JS/авторизации"))
    return []


def fetch_habr():
    SKIPPED.append(("Habr Freelance", "сервис закрыт навсегда"))
    return []


def sort_key(lead):
    fresh = lead.get("fresh")
    if fresh is None:
        fresh = 9999
    score = lead.get("score")
    if score is None:
        score = 0
    return (fresh, -score)


def threshold_for(lead):
    src = lead.get("source", "")
    if src.startswith("Telegram"):
        return 60
    if src in ("FL.ru", "Freelance.ru"):
        # новые id = опубликованные в этом прогоне (без конкурентов)
        return STALE_MINUTES
    if src == "GitHub issues":
        return 60
    return 30


def main():
    os.makedirs(PLANS, exist_ok=True)
    all_leads = []
    source_counts = []

    sources = [
        ("FL.ru", fetch_fl_ru),
        ("Freelance.ru", fetch_freelance_ru),
        ("Telegram", fetch_telegram),
        ("GitHub issues", fetch_github),
        ("Kwork", fetch_kwork),
        ("YouDo", fetch_youdo),
        ("Habr Freelance", fetch_habr),
    ]

    for name, fn in sources:
        before = len(SKIPPED)
        try:
            res = fn()
        except Exception as e:
            res = []
            SKIPPED.append((name, "непредвиденная ошибка: " + str(e)[:120]))
        skipped_reason = ""
        for sname, sreason in SKIPPED:
            if sname == name or sname.startswith(name.split()[0]):
                skipped_reason = sreason
        if res:
            status = "ok"
        elif skipped_reason:
            status = "skipped"
        else:
            status = "empty"
        source_counts.append({"source": name, "status": status, "count": len(res), "reason": skipped_reason})
        all_leads.extend(res)

    # глобальная актуальность: старше суток отбрасываем
    before_filter = len(all_leads)
    all_leads = [l for l in all_leads if (l.get("fresh") or 0) <= STALE_MINUTES]

    # load existing, clean stale
    existing = []
    if os.path.exists(LEADS_PATH):
        try:
            with open(LEADS_PATH, "r", encoding="utf-8") as f:
                existing = json.load(f)
                if not isinstance(existing, list):
                    existing = []
        except Exception:
            existing = []
    existing_before = len(existing)
    cleaned_existing = []
    for e in existing:
        if not isinstance(e, dict):
            continue
        dt = to_dt(e.get("published_at")) or to_dt(e.get("time"))
        if dt is not None:
            age = int(round((now_utc() - dt).total_seconds() / 60.0))
            if age < 0:
                age = 0
            if age > STALE_MINUTES:
                continue
            e["fresh"] = age
        else:
            e["fresh"] = e.get("fresh", 0)
            if e["fresh"] > STALE_MINUTES:
                continue
        f = e.get("fresh", 0)
        if f <= 30:
            e["competitor_note"] = "свежий пост, откликнуться ещё никто не успел"
        elif f <= 60:
            e["competitor_note"] = "свежий пост (менее часа), откликов ещё мало"
        else:
            e["competitor_note"] = "возможны отклики"
        cleaned_existing.append(e)
    existing = cleaned_existing
    removed_stale = existing_before - len(existing)

    existing_ids = {e.get("id") for e in existing if isinstance(e, dict)}
    new_all = [l for l in all_leads if l["id"] not in existing_ids]
    # без конкурентов: только свежие (по порогу источника) — идут в new.json
    new_fresh = [l for l in new_all if (l.get("fresh") or 0) <= threshold_for(l)]

    new_fresh.sort(key=sort_key)
    # база хранит все актуальные новые (для дедупа)
    merged = existing + new_all
    merged.sort(key=sort_key)
    if len(merged) > 5000:
        merged = merged[-5000:]

    with open(LEADS_PATH, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    with open(NEW_PATH, "w", encoding="utf-8") as f:
        json.dump(new_fresh, f, ensure_ascii=False, indent=2)
    status_obj = {
        "run_at": now_iso(),
        "total_leads": len(merged),
        "new_this_run": len(new_fresh),
        "new_all_this_run": len(new_all),
        "promo_skipped": PROMO_SKIPPED,
        "non_order_skipped": NON_ORDER_SKIPPED,
        "tg_taken": TG_TAKEN,
        "tg_dropped_date": TG_DROPPED_DATE,
        "removed_stale": removed_stale,
        "fresh_new": len([l for l in new_fresh if (l.get("fresh") or 0) <= 30]),
        "sources": source_counts,
    }
    with open(STATUS_PATH, "w", encoding="utf-8") as f:
        json.dump(status_obj, f, ensure_ascii=False, indent=2)

    # stdout report
    print("CLIENT_LEADS_RUN")
    print("total_leads_in_db:", len(merged))
    print("new_this_run:", len(new_fresh))
    print("new_all_this_run:", len(new_all))
    print("promo_skipped:", PROMO_SKIPPED)
    print("non_order_skipped:", NON_ORDER_SKIPPED)
    print("tg_taken:", TG_TAKEN)
    print("tg_dropped_date:", TG_DROPPED_DATE)
    print("removed_stale:", removed_stale)
    print("sources:")
    for sc in source_counts:
        print(f"  {sc['source']}: {sc['status']} ({sc['count']}) {sc['reason']}")
    print("skipped:")
    for sname, sreason in SKIPPED:
        print(f"  {sname}: {sreason}")
    print("new_leads:")
    for l in new_fresh[:10]:
        print(f"  - [{l['score']}] fresh={l['fresh']}min {l['title']} | {l['source']} | {l['url']} | {l['competitor_note']}")
    print("NEW_COUNT=" + str(len(new_fresh)))


if __name__ == "__main__":
    main()
