#!/usr/bin/env python3
"""Патч creatorbot_topup_fixed.js в репозитории botfactory через GitHub API.

Добавляет кнопку «📋 Отчёт автопилота» в экран «💰 Заработок» и обработчик
cbData === "earn_autopilot_report", который показывает последние 5 записей
из plans/autopilot-journal.md (BOTFACTORY-OC) и кнопку «Назад».

Идемпотентен: если правка уже применена, ничего не делает.
"""
import base64, json, os, sys, urllib.request, urllib.error

OWNER = "vana30421-cpu"
REPO = "botfactory"
PATH = "creatorbot_topup_fixed.js"
BRANCH = "main"

TOKEN = os.environ.get("BOTFACTORY_TOKEN") or os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    print("ERROR: no GITHUB_TOKEN/BOTFACTORY_TOKEN", file=sys.stderr)
    sys.exit(1)

API = "https://api.github.com"

def gh(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        msg = e.read().decode()
        try:
            msg = json.loads(msg).get("message", msg)
        except Exception:
            pass
        return e.code, {"error": msg}

# 1. read file metadata to get blob sha
code, info = gh("GET", f"{API}/repos/{OWNER}/{REPO}/contents/{PATH}?ref={BRANCH}")
if code != 200:
    print("READ_FAIL", code, info, file=sys.stderr)
    sys.exit(1)
sha = info["sha"]
# read blob via git blobs API (contents API omits content for large files)
code, blob = gh("GET", f"{API}/repos/{OWNER}/{REPO}/git/blobs/{sha}")
if code != 200:
    print("BLOB_READ_FAIL", code, blob, file=sys.stderr)
    sys.exit(1)
content = base64.b64decode(blob["content"]).decode("utf-8")

# idempotency
if "earn_autopilot_report" in content:
    print("already_patched")
    sys.exit(0)

# 2. patch: button in _kb
old_kb = '''                    const _kb = { inline_keyboard: [
                        [_earnBtnRich("📢 Подписки", "earn_sub_menu", "primary"), _earnBtnRich("📝 Посты", "earn_posts_menu", "primary")],
                        [_earnBtnRich("📜 История", "earn_hist"), _earnBtnRich("📊 Статистика", "earn_stats")],
                        [_earnBtnRich("🔄 Обновить", "earn_refresh"), _earnBtnRich("📚 Ещё", "earn_more", "primary")]
                    ] };'''
new_kb = '''                    const _kb = { inline_keyboard: [
                        [_earnBtnRich("📢 Подписки", "earn_sub_menu", "primary"), _earnBtnRich("📝 Посты", "earn_posts_menu", "primary")],
                        [_earnBtnRich("📜 История", "earn_hist"), _earnBtnRich("📊 Статистика", "earn_stats")],
                        [_earnBtnRich("🔄 Обновить", "earn_refresh"), _earnBtnRich("📚 Ещё", "earn_more", "primary")],
                        [_earnBtnRich("📋 Отчёт автопилота", "earn_autopilot_report")]
                    ] };'''
if old_kb not in content:
    print("PATCH_FAIL: kb block not found", file=sys.stderr)
    sys.exit(1)
content = content.replace(old_kb, new_kb, 1)

# 3. patch: handler before cr_earn block
anchor = '                if (cbData === "cr_earn" || cbData === "earn_refresh" || text === "💰 Заработок") {'
handler = '''                if (cbData === "earn_autopilot_report") {
                    let _jr = "";
                    try { const _jrRes = await fetch("https://raw.githubusercontent.com/vana30421-cpu/BOTFACTORY-OC/main/plans/autopilot-journal.md"); _jr = await _jrRes.text(); } catch (e) { _jr = ""; }
                    const _jlines = _jr.split("\\n").filter(function(l){ return String(l).trim().indexOf("-") === 0; }).slice(-5);
                    const _jtxt = "📋 <b>Отчёт автопилота</b>\\n\\n" + (_jlines.length ? _jlines.join("\\n") : "Записей нет");
                    const _jkb = { inline_keyboard: [[_earnBtnRich("⬅️ Назад в Заработок", "cr_earn")]] };
                    if (cb) return await this.editMsg(chatId, messageId, _jtxt, token, _jkb, "HTML", true);
                    return await this.sendMsg(chatId, _jtxt, token, _jkb, "HTML", null, true);
                }
'''
if anchor not in content:
    print("PATCH_FAIL: anchor not found", file=sys.stderr)
    sys.exit(1)
content = content.replace(anchor, handler + anchor, 1)

# 4. write file
new_b64 = base64.b64encode(content.encode("utf-8")).decode("ascii")
code, info = gh("PUT", f"{API}/repos/{OWNER}/{REPO}/contents/{PATH}", {
    "message": "Autopilot: add earn_autopilot_report button and handler",
    "content": new_b64,
    "sha": sha,
    "branch": BRANCH,
})
if code not in (200, 201):
    print("WRITE_FAIL", code, info, file=sys.stderr)
    sys.exit(1)
new_sha = info.get("commit", {}).get("sha", "")
print("patched commit=" + new_sha)
sys.exit(0)
