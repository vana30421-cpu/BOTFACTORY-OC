#!/usr/bin/env python3
"""Поиск клиентов (мелкие заказы) для Егора.

Источники: FL.ru RSS, freelance.ru HTML, Telegram-каналы (t.me/s), GitHub issues.
Без ключей и платных API. Результат: plans/client-leads.json (все) и
plans/client-leads-new.json (новые за прогон).
"""
import datetime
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


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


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


def make_lead(id_, title, source, url, budget, text):
    score, reason = score_lead(title, text, budget)
    return {
        "id": id_,
        "title": (title or "").strip()[:200],
        "source": source,
        "url": url,
        "budget": budget,
        "time": now_iso(),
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
        budget = parse_budget(title + " " + desc)
        out.append(make_lead(
            "fl_" + link.rsplit("/", 1)[-1].replace(".html", ""),
            title, "FL.ru", link, budget, desc))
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
        budget = parse_budget(title + " " + desc)
        out.append(make_lead("freelance_ru_" + tid, title, "Freelance.ru", task_url, budget, desc))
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
        matches = re.findall(
            r'data-post="([^"]+)"[\s\S]*?tgme_widget_message_text[^>]*>(.*?)</div>',
            raw, re.S)
        if not matches:
            SKIPPED.append(("Telegram " + ch, "нет сообщений или разметка изменилась"))
            continue
        for post, txt_html in matches:
            txt = htmlmod.unescape(re.sub(r"<[^>]+>", " ", txt_html)).strip()
            if not txt or len(txt) < 15:
                continue
            title = txt.split("\n")[0].strip()[:120]
            if len(title) < 8:
                title = txt[:80].strip()
            budget = parse_budget(txt)
            out.append(make_lead(
                "tg_" + post.replace("/", "_"),
                title, "Telegram " + ch,
                "https://t.me/" + post, budget, txt))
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
            budget = None
            out.append(make_lead(
                "gh_" + iid, title, "GitHub issues",
                it.get("html_url"), budget, text))
    return out


def fetch_kwork():
    # Kwork проекты рендерятся через JS, без ключей не парсятся.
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
        # if function itself appended skipped, count status
        status = "skipped" if (len(SKIPPED) > before) and not res else ("ok" if res else "empty")
        # more precise: if any skipped entry with this name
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

    # dedup
    existing = []
    if os.path.exists(LEADS_PATH):
        try:
            with open(LEADS_PATH, "r", encoding="utf-8") as f:
                existing = json.load(f)
                if not isinstance(existing, list):
                    existing = []
        except Exception:
            existing = []
    existing_ids = {e.get("id") for e in existing if isinstance(e, dict)}
    new_leads = [l for l in all_leads if l["id"] not in existing_ids]
    # merge (append new)
    merged = existing + new_leads
    # keep file reasonable size (last 5000)
    if len(merged) > 5000:
        merged = merged[-5000:]

    with open(LEADS_PATH, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    with open(NEW_PATH, "w", encoding="utf-8") as f:
        json.dump(new_leads, f, ensure_ascii=False, indent=2)
    status_obj = {
        "run_at": now_iso(),
        "total_leads": len(merged),
        "new_this_run": len(new_leads),
        "sources": source_counts,
    }
    with open(STATUS_PATH, "w", encoding="utf-8") as f:
        json.dump(status_obj, f, ensure_ascii=False, indent=2)

    # stdout report
    print("CLIENT_LEADS_RUN")
    print("total_leads_in_db:", len(merged))
    print("new_this_run:", len(new_leads))
    print("sources:")
    for sc in source_counts:
        print(f"  {sc['source']}: {sc['status']} ({sc['count']}) {sc['reason']}")
    print("skipped:")
    for sname, sreason in SKIPPED:
        print(f"  {sname}: {sreason}")
    print("new_leads:")
    for l in new_leads[:10]:
        print(f"  - [{l['score']}] {l['title']} | {l['source']} | {l['url']} | {l['reason']}")
    # also print JSON line for machine parsing
    print("NEW_COUNT=" + str(len(new_leads)))


if __name__ == "__main__":
    main()
