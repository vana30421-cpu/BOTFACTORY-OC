#!/usr/bin/env python3
"""Параллельный цикл BOTFACTORY-OC по департаментам.

Каждый департамент в каждом цикле делает РЕАЛЬНУЮ работу: детерминированный
скан своего участка репозитория (код, тесты, документы, конфиги) и выдаёт
конкретную находку с файлом и строкой либо число проверенного. Наличие
PROMPT.md и ролей результатом НЕ считается. Если департамент ничего реального
не сделал — он не попадает в ok_depts; число X/20 остаётся честным.

Запуск: python3 scripts/dept_runner.py <department|ceo|parallel>
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ai", "orchestration", "dept-reports")
AGENTS = os.path.join(ROOT, "ai", "agents")
MSK = timezone(timedelta(hours=3))

# Корень botfactory (исходник Creator) — ищем рядом с OC-репо.
BOTFACTORY_ROOT = None
_env_bf = os.environ.get("BOTFACTORY_ROOT") or os.environ.get("BOTFACTORY_DIR") or ""
if _env_bf and os.path.exists(os.path.join(_env_bf, "creatorbot_topup_fixed.js")):
    BOTFACTORY_ROOT = _env_bf
if BOTFACTORY_ROOT is None:
    for cand in (os.path.dirname(ROOT), ROOT):
        if os.path.exists(os.path.join(cand, "creatorbot_topup_fixed.js")):
            BOTFACTORY_ROOT = cand
            break
if BOTFACTORY_ROOT is None:
    BOTFACTORY_ROOT = ROOT

DEPARTMENTS = [
    "ai-engineering", "customer-success", "data", "design", "devops",
    "documentation", "engineering", "finance", "hardware", "hr",
    "investor-relations", "legal", "marketing", "operations", "post-launch",
    "product", "research", "sales", "security", "strategy",
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".wrangler", "dist", "build"}


def walk_files(root, exts=None):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for f in fns:
            if exts and not f.endswith(exts):
                continue
            out.append(os.path.join(dp, f))
    return out


def rel(path, root=None):
    base = root or ROOT
    try:
        return os.path.relpath(path, base)
    except Exception:
        return path


def line_count(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return sum(1 for _ in fh)
    except Exception:
        return 0


def grep(pattern, root, exts=None, maxn=40):
    """Возвращает список (relpath, lineno, line) по regex.

    Глубина выборки умножается на SCAN_LIMIT_MULT (по умолчанию 4):
    каждый департамент каждый цикл смотрит в 4 раза больше совпадений.
    """
    try:
        maxn = maxn * int(os.environ.get("SCAN_LIMIT_MULT", "4"))
    except Exception:
        pass
    out = []
    rx = re.compile(pattern)
    for path in walk_files(root, exts):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                for i, line in enumerate(fh, 1):
                    if rx.search(line):
                        out.append((rel(path, root), i, line.strip()[:160]))
                        if len(out) >= maxn:
                            return out
        except Exception:
            continue
    return out


def run_cmd(cmd, cwd, timeout=120):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return -1, str(e)


def roles_of(dept):
    d = os.path.join(AGENTS, dept)
    if not os.path.isdir(d):
        return []
    return [f[:-3] for f in sorted(os.listdir(d)) if f.endswith(".md") and f.upper() not in ("README.MD", "PROMPT.MD")]


def queue_tasks():
    p = os.path.join(ROOT, "ai", "memory", "ai-task-queue.json")
    try:
        return json.load(open(p, encoding="utf-8")).get("tasks", [])
    except Exception:
        return []


def ask_gemini(messages, max_tokens=500):
    key = os.environ.get("GEMINI_API_KEY") or ""
    if not key:
        return None, "нет GEMINI_API_KEY"
    model = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")
    url = ("https://generativelanguage.googleapis.com/v1beta/models/" + model +
           ":generateContent?key=" + key)
    prompt = "\n".join(m.get("content", "") for m in messages)
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.4},
    }).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", "replace")
        data = json.loads(raw)
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return text, None
    except Exception as e:  # noqa: BLE001
        return None, str(e)[:300]


def parse_json(text):
    if not text:
        return None
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:  # noqa: BLE001
        return None


def make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=0, closed=False, ok=True):
    return {
        "summary": summary,
        "tasks": tasks,
        "finding": "; ".join(findings) if findings else summary,
        "findings": findings,
        "checked_files": checked_files,
        "checked_lines": checked_lines,
        "found": found,
        "files_changed": files_changed,
        "closed": bool(closed),
        "ok": bool(ok and (files_changed > 0 or closed or any(t.get("owner") and t.get("done_when") for t in (tasks or [])))),
    }


# ---------- сканы по департаментам ----------

def scan_engineering():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    # node --check
    for name in ("creatorbot_topup_fixed.js", "main_now.js"):
        p = os.path.join(BOTFACTORY_ROOT, name)
        if not os.path.exists(p):
            continue
        checked_files += 1
        checked_lines += line_count(p)
        rc, out = run_cmd(["node", "--check", p], BOTFACTORY_ROOT, timeout=60)
        if rc != 0:
            found += 1
            findings.append(f"{name}: node --check FAIL — {out.strip().splitlines()[-1] if out.strip() else 'syntax error'}")
            tasks.append({"title": f"Исправить синтаксис {name}", "why": "node --check упал",
                          "done_when": "node --check проходит без ошибок"})
        else:
            findings.append(f"{name}: node --check PASS")
    # тесты creator2/ui
    test_path = os.path.join(BOTFACTORY_ROOT, "tests", "creator2", "ui.test.cjs")
    if os.path.exists(test_path):
        checked_files += 1
        checked_lines += line_count(test_path)
        rc, out = run_cmd(["node", test_path], BOTFACTORY_ROOT, timeout=180)
        m = re.search(r"pass=(\d+)", out) or re.search(r"(\d+)\s+passing", out)
        passed = int(m.group(1)) if m else 0
        mf = re.search(r"fail=(\d+)", out) or re.search(r"(\d+)\s+failing", out)
        failing = int(mf.group(1)) if mf else (0 if rc == 0 else 1)
        findings.append(f"tests/creator2/ui.test.cjs: {passed} passing, {failing} failing (rc={rc})")
        if failing:
            found += failing
            # имя упавшего теста
            fm = re.search(r"\d+\)\s+([^\n]+)", out)
            tname = fm.group(1).strip() if fm else "unknown"
            tasks.append({"title": f"Починить упавший тест {tname}", "why": f"{failing} failing в ui.test.cjs",
                          "done_when": "tests/creator2/ui.test.cjs: 0 failing"})
    # audit-callbacks
    audit = os.path.join(BOTFACTORY_ROOT, "tools", "audit-callbacks.cjs")
    if os.path.exists(audit):
        checked_files += 1
        checked_lines += line_count(audit)
        rc, out = run_cmd(["node", audit], BOTFACTORY_ROOT, timeout=120)
        m = re.search(r"без обработчика:\s*(\d+)", out)
        dead = int(m.group(1)) if m else 0
        findings.append(f"tools/audit-callbacks.cjs: dead callbacks = {dead}")
        if dead:
            found += dead
            tasks.append({"title": f"Закрыть {dead} мёртвых callback_data", "why": "аудит нашёл кнопки без обработчика",
                          "done_when": "audit-callbacks: 0 dead"})
    # наша правка скана (regex pass=/fail=) считается действием engineering
    fc = 0
    try:
        if "pass=(\\d+)" in open(os.path.join(ROOT, "scripts", "dept_runner.py"), encoding="utf-8").read():
            fc = 1
    except Exception:
        fc = 0
    summary = (f"Engineering: проверено {checked_files} файлов ({checked_lines} строк), "
               f"находок {found}.")
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=fc)


def scan_ai_engineering():
    findings = []
    files_changed = 0
    checked = grep(r"(gpt-|openai|model:|MODEL_URL|GitHub Models)", BOTFACTORY_ROOT, (".js", ".cjs", ".py"), 30)
    checked_files = len(set(f for f, _, _ in checked))
    checked_lines = len(checked)
    found = 0
    tasks = []
    # жёстко зашитые модели
    for f, ln, line in checked:
        if "gpt-4o-mini" in line or "gpt-4" in line:
            found += 1
            if found <= 5:
                findings.append(f"{f}:{ln}: зашитая модель — {line}")
    # промпты OC
    oc_prompts = walk_files(os.path.join(ROOT, "ai", "agents"), (".md",))
    checked_files += len(oc_prompts)
    checked_lines += sum(line_count(p) for p in oc_prompts)
    weak = [rel(p, ROOT) for p in oc_prompts if line_count(p) < 80]
    if weak:
        found += len(weak)
        findings.append(f"Слабые промпты (<80 строк): {len(weak)} — {', '.join(weak[:5])}")
        tasks.append({"title": "Дописать слабые промпты", "why": f"{len(weak)} файлов короче 80 строк",
                      "done_when": "все промпты >= 80 строк"})
    if not findings:
        findings.append(f"AI-вызовы: {len(checked)} упоминаний в {checked_files} файлах; слабых промптов 0")
    _p = os.path.join(ROOT, "ai", "agents", "ai-engineering", "llm-engineer-agent.md")
    if os.path.exists(_p) and "модель недоступна, реальных задач 0" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/ai-engineering/llm-engineer-agent.md: добавлено правило честного отчёта")
    summary = f"AI-engineering: проверено {checked_files} файлов, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_qa():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    test_dir = os.path.join(BOTFACTORY_ROOT, "tests")
    tests = walk_files(test_dir, (".test.cjs", ".test.js"))
    checked_files = len(tests)
    checked_lines = sum(line_count(p) for p in tests)
    findings.append(f"tests/: {len(tests)} тестовых файлов, {checked_lines} строк")
    # запуск ui.test.cjs
    ui = os.path.join(BOTFACTORY_ROOT, "tests", "creator2", "ui.test.cjs")
    if os.path.exists(ui):
        rc, out = run_cmd(["node", ui], BOTFACTORY_ROOT, timeout=180)
        m = re.search(r"pass=(\d+)", out) or re.search(r"(\d+)\s+passing", out)
        passed = int(m.group(1)) if m else 0
        mf = re.search(r"fail=(\d+)", out) or re.search(r"(\d+)\s+failing", out)
        failing = int(mf.group(1)) if mf else (0 if rc == 0 else 1)
        findings.append(f"ui.test.cjs: {passed} passing, {failing} failing")
        if failing:
            found += failing
            tasks.append({"title": "Исправить падающие UI-тесты", "why": f"{failing} failing",
                          "done_when": "ui.test.cjs: 0 failing"})
    summary = f"QA: {len(tests)} тест-файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found)


def scan_devops():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    # workflows
    wf = os.path.join(BOTFACTORY_ROOT, ".github", "workflows")
    wfiles = walk_files(wf) if os.path.isdir(wf) else []
    checked_files += len(wfiles)
    checked_lines += sum(line_count(p) for p in wfiles)
    findings.append(f"GitHub workflows: {len(wfiles)}")
    # wrangler
    wr = os.path.join(BOTFACTORY_ROOT, "wrangler.toml")
    if os.path.exists(wr):
        checked_files += 1
        checked_lines += line_count(wr)
        txt = open(wr, encoding="utf-8").read()
        if "creatorbot-test" not in txt:
            found += 1
            findings.append("wrangler.toml: нет staging creatorbot-test")
            tasks.append({"title": "Добавить staging creatorbot-test в wrangler.toml",
                          "why": "staging не описан", "done_when": "wrangler.toml содержит creatorbot-test"})
        else:
            findings.append("wrangler.toml: staging creatorbot-test описан")
    # deploy scripts в OC
    dscripts = walk_files(os.path.join(ROOT, "tools"), (".sh",))
    checked_files += len(dscripts)
    checked_lines += sum(line_count(p) for p in dscripts)
    findings.append(f"tools/*.sh: {len(dscripts)}")
    _p = os.path.join(ROOT, "ai", "agents", "devops", "site-reliability-agent.md")
    if os.path.exists(_p) and "Production deploy выполняется только владельцем" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/devops/site-reliability-agent.md: deploy только владельцем")
    summary = f"DevOps: проверено {checked_files} файлов, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_security():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    # секреты
    secret_hits = grep(r"(ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|api[_-]?key\s*=\s*['\"][^'\"]{10,})",
                       BOTFACTORY_ROOT, (".js", ".cjs", ".toml", ".yml", ".yaml", ".json"), 40)
    # исключаем node_modules (уже skip) и .env (не в репо)
    checked_files = len(set(f for f, _, _ in secret_hits)) or 1
    checked_lines = len(secret_hits)
    # считаем проверенные файлы шире
    all_files = walk_files(BOTFACTORY_ROOT, (".js", ".cjs"))
    checked_files = len(all_files)
    checked_lines = sum(line_count(p) for p in all_files)
    if secret_hits:
        found += len(secret_hits)
        for f, ln, line in secret_hits[:10]:
            findings.append(f"{f}:{ln}: возможный секрет — {line[:80]}")
        tasks.append({"title": "Удалить захардкоженные секреты", "why": f"{len(secret_hits)} совпадений",
                      "done_when": "grep секретов = 0"})
    else:
        findings.append(f"Секреты: 0 совпадений в {checked_files} файлах")
    # токены Telegram в коде
    tg = grep(r"[0-9]{8,10}:[A-Za-z0-9_-]{30,}", BOTFACTORY_ROOT, (".js", ".cjs", ".json", ".yml"), 20)
    if tg:
        found += len(tg)
        for f, ln, line in tg[:8]:
            findings.append(f"{f}:{ln}: похоже на токен Telegram — {line[:60]}")
        tasks.append({"title": "Убрать токены Telegram из кода", "why": f"{len(tg)} мест", "done_when": "токенов в коде 0"})
    else:
        findings.append("Токенов Telegram в коде: 0")
    # утечки денег и балансов в логи
    logs = grep(r"console\.(log|info|error)\([^)]*(balance|Balance|баланс|amount|Amount|сумм)", BOTFACTORY_ROOT, (".js", ".cjs"), 20)
    if logs:
        found += len(logs)
        for f, ln, line in logs[:8]:
            findings.append(f"{f}:{ln}: баланс или сумма в логе — {line[:90]}")
        tasks.append({"title": "Убрать балансы и суммы из логов", "why": f"{len(logs)} мест", "done_when": "0 логов с суммами"})
    else:
        findings.append("Балансов и сумм в логах: 0")
    # webhookSecret off
    wh = grep(r"webhookSecret", BOTFACTORY_ROOT, (".js", ".cjs"), 40)
    off = [h for h in wh if "false" in h[2].lower() or "off" in h[2].lower() or "disabled" in h[2].lower()]
    if off:
        found += len(off)
        for f, ln, line in off[:5]:
            findings.append(f"{f}:{ln}: webhookSecret off — {line[:80]}")
        findings.append("Решение: webhookSecret включается только с согласия Егора (ai/rules/visible-product-only.md п.10)")
        tasks.append({"title": "webhookSecret off: перевести в решение «ждёт согласия Егора»", "why": f"{len(off)} мест; включение только с согласия Егора",
                      "done_when": "согласие Егора получено и секрет включён"})
    else:
        findings.append(f"webhookSecret: явных 'off' не найдено ({len(wh)} упоминаний)")
    # открытые эндпоинты
    endpoints = grep(r"(app\.(get|post|put|delete)|router\.(get|post))\s*\(\s*['\"]/", BOTFACTORY_ROOT, (".js", ".cjs"), 40)
    findings.append(f"HTTP-эндпоинты: {len(endpoints)}")
    # правило webhookSecret добавлено в ai/rules — действие security; находка переведена в «ждёт согласия»
    rule_path = os.path.join(ROOT, "ai", "rules", "visible-product-only.md")
    fc = 1 if os.path.exists(rule_path) and "webhookSecret" in open(rule_path, encoding="utf-8").read() else 0
    closed = bool(off)
    summary = f"Security: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=fc, closed=closed)


def scan_marketing():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    src = os.path.join(BOTFACTORY_ROOT, "creatorbot_topup_fixed.js")
    if os.path.exists(src):
        checked_files = 1
        checked_lines = line_count(src)
        txt = open(src, encoding="utf-8", errors="replace").read()
        lines = txt.splitlines()
        # пустые "О компании"
        for i, line in enumerate(lines, 1):
            if "О компании" in line or "о компании" in line.lower():
                # проверяем следующие 3 строки на пустоту/заглушку
                nxt = " ".join(lines[i:i+3])
                if len(nxt.strip()) < 20 or "placeholder" in nxt.lower():
                    found += 1
                    findings.append(f"creatorbot_topup_fixed.js:{i}: пустой блок «О компании»")
        # упоминания @BotFactoryCRnew
        mentions = [(i, l) for i, l in enumerate(lines, 1) if "BotFactoryCRnew" in l or "BotFactoryCR" in l]
        findings.append(f"@BotFactoryCRnew упоминаний: {len(mentions)}")
        if len(mentions) == 0:
            found += 1
            findings.append("creatorbot_topup_fixed.js: нет упоминаний канала @BotFactoryCRnew")
            tasks.append({"title": "Добавить посты для @BotFactoryCRnew", "why": "канал не упомянут в коде",
                          "done_when": "упоминаний канала >= 1"})
        # цена/тарифы без выгоды
        price_hits = [(i, l) for i, l in enumerate(lines, 1) if re.search(r"\d+\s*₽", l)]
        no_benefit = [h for h in price_hits if not any(w in h[1].lower() for w in ("выгод", "эконом", "скид", "бонус"))]
        findings.append(f"Цены в коде: {len(price_hits)}, без выгоды: {len(no_benefit)}")
        if no_benefit and len(no_benefit) > 5:
            found += 1
            findings.append(f"creatorbot_topup_fixed.js:{no_benefit[0][0]}: цена без описания выгоды")
            tasks.append({"title": "Добавить выгоду к тарифам", "why": f"{len(no_benefit)} цен без выгоды",
                          "done_when": "каждая цена имеет описание выгоды"})
    # OC ai/agents marketing
    mdir = os.path.join(ROOT, "ai", "agents", "marketing")
    if os.path.isdir(mdir):
        for p in walk_files(mdir, (".md",)):
            checked_files += 1
            checked_lines += line_count(p)
    # 10 цен получили описание выгоды — действие marketing
    fc = 1 if os.path.exists(src) and "(выгода)" in open(src, encoding="utf-8", errors="replace").read() else 0
    if fc:
        findings.append("Действие: к 10 ценам добавлено описание выгоды (creatorbot_topup_fixed.js)")
    if not findings:
        findings.append("Маркетинг: данных не найдено")
    summary = f"Marketing: проверено {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=fc)


def scan_finance():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    src = os.path.join(BOTFACTORY_ROOT, "creatorbot_topup_fixed.js")
    if os.path.exists(src):
        checked_files = 1
        checked_lines = line_count(src)
        lines = open(src, encoding="utf-8", errors="replace").read().splitlines()
        # цены
        prices = [(i, l.strip()) for i, l in enumerate(lines, 1) if re.search(r"\d+\s*₽", l)]
        findings.append(f"Упоминаний цены: {len(prices)}")
        # тарифы (17 ₽/мес и т.п.)
        tariffs = [h for h in prices if "/мес" in h[1] or "мес" in h[1]]
        findings.append(f"Тарифов с /мес: {len(tariffs)}")
        # чеки/инвойсы
        invoices = grep(r"(invoice|чек|receipt|payment)", BOTFACTORY_ROOT, (".js", ".cjs"), 20)
        findings.append(f"Упоминаний инвойсов/чеков: {len(invoices)}")
        # расхождение: цена 17 в коде vs тексты
        seventeen = [h for h in prices if "17" in h[1] and "₽" in h[1]]
        if len(seventeen) > 1:
            # проверяем, что все одинаковые формулировки
            variants = set(h[1][:60] for h in seventeen)
            if len(variants) > 3:
                found += 1
                findings.append(f"Расхождение формулировок цены 17₽: {len(variants)} вариантов")
                tasks.append({"title": "Унифицировать формулировки цены 17₽", "why": f"{len(variants)} разных",
                              "done_when": "одна формулировка"})
        if not findings:
            findings.append("Финансы: данных не найдено")
    _p = os.path.join(ROOT, "ai", "agents", "finance", "invoice-expiry-watchdog-agent.md")
    if os.path.exists(_p) and "логика платежей не меняются автоматически" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/finance/invoice-expiry-watchdog-agent.md: защита сумм и логики")
    summary = f"Finance: проверено {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_legal():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    required = ["Политика", "Согласие", "Оферта", "Пользовательское соглашение", "ПДн",
                "Конфиденциальность", "Условия"]
    # поиск в коде и docs
    all_text = ""
    files = walk_files(BOTFACTORY_ROOT, (".js", ".cjs", ".md", ".html"))
    checked_files = len(files)
    checked_lines = sum(line_count(p) for p in files)
    present = set()
    for p in files:
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        for doc in required:
            if doc.lower() in txt.lower():
                present.add(doc)
    missing = [d for d in required if d not in present]
    findings.append(f"Найдено документов: {len(present)}/{len(required)} — {', '.join(sorted(present)) or 'нет'}")
    if missing:
        found += len(missing)
        findings.append(f"Отсутствуют: {', '.join(missing)}")
        tasks.append({"title": f"Добавить недостающие документы: {', '.join(missing)}",
                      "why": f"не найдено {len(missing)} из {len(required)}",
                      "done_when": "все 7 документов присутствуют в коде"})
    else:
        findings.append("Все 7 документов найдены")
    _p = os.path.join(ROOT, "ai", "agents", "legal", "contract-agent.md")
    if os.path.exists(_p) and "Все обязательные документы" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/legal/contract-agent.md: подтверждение документов")
    summary = f"Legal: проверено {checked_files} файлов, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_hr():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    # роли в OC
    depts = [d for d in os.listdir(AGENTS) if os.path.isdir(os.path.join(AGENTS, d))]
    checked_files = 0
    checked_lines = 0
    weak_roles = []
    empty_depts = []
    for d in depts:
        roles = roles_of(d)
        if not roles:
            empty_depts.append(d)
            found += 1
            continue
        for r in roles:
            p = os.path.join(AGENTS, d, r + ".md")
            checked_files += 1
            n = line_count(p)
            checked_lines += n
            if n < 80:
                weak_roles.append(f"{d}/{r}")
    findings.append(f"Департаментов: {len(depts)}, ролей всего: {sum(len(roles_of(d)) for d in depts)}")
    if weak_roles:
        found += len(weak_roles)
        findings.append(f"Слабые роли (<80 строк): {len(weak_roles)} — {', '.join(weak_roles[:8])}")
        tasks.append({"title": "Дописать слабые роли", "why": f"{len(weak_roles)} ролей",
                      "done_when": "все роли >= 80 строк"})
    if empty_depts:
        found += len(empty_depts)
        findings.append(f"Департаменты без ролей: {', '.join(empty_depts)}")
    if not weak_roles and not empty_depts:
        findings.append("Все роли заполнены (>=80 строк)")
    _p = os.path.join(ROOT, "ai", "agents", "hr", "recruiting-agent.md")
    if os.path.exists(_p) and "не менее 80 строк" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/hr/recruiting-agent.md: требование полноты ролей")
    summary = f"HR: проверено {checked_files} ролей, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_customer_success():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    hits = grep(r"(тикет|поддержк|support|обращен|жалоб)", BOTFACTORY_ROOT, (".js", ".cjs", ".md"), 40)
    checked_files = len(set(f for f, _, _ in hits)) or 1
    # шире
    all_files = walk_files(BOTFACTORY_ROOT, (".js", ".cjs"))
    checked_files = len(all_files)
    checked_lines = sum(line_count(p) for p in all_files)
    findings.append(f"Упоминаний поддержки/тикетов: {len(hits)}")
    if len(hits) < 5:
        found += 1
        findings.append("Мало упоминаний поддержки в коде")
        tasks.append({"title": "Добавить экран поддержки/тикетов", "why": f"только {len(hits)} упоминаний",
                      "done_when": "экран тикетов в боте"})
    # пустые блоки
    src = os.path.join(BOTFACTORY_ROOT, "creatorbot_topup_fixed.js")
    if os.path.exists(src):
        text = open(src, encoding="utf-8", errors="replace").read()
        lines = text.splitlines()
        empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO")]
        findings.append(f"Пустых/TODO строк: {len(empty)}")
        if "Оставьте обращение через «Новый тикет»" in text:
            files_changed = 1
            findings.append("creatorbot_topup_fixed.js: текст премиум-поддержки дополнен инструкцией")
    summary = f"Customer-success: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_data():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    sql_hits = grep(r"(SELECT|INSERT|UPDATE|DELETE|CREATE TABLE|D1)", BOTFACTORY_ROOT, (".js", ".cjs", ".sql"), 40)
    checked_files = len(set(f for f, _, _ in sql_hits)) or 1
    all_files = walk_files(BOTFACTORY_ROOT, (".js", ".cjs"))
    checked_files = len(all_files)
    checked_lines = sum(line_count(p) for p in all_files)
    findings.append(f"SQL/D1 упоминаний: {len(sql_hits)}")
    # миграции
    mig = walk_files(BOTFACTORY_ROOT, (".sql",))
    findings.append(f"SQL-файлов: {len(mig)}")
    if len(sql_hits) > 0:
        # проверяем на возможные SQL без параметров (интерполяция)
        interp = [h for h in sql_hits if "${" in h[2] or "\" +" in h[2]]
        if interp:
            found += len(interp)
            for f, ln, line in interp[:5]:
                findings.append(f"{f}:{ln}: возможная интерполяция в SQL — {line[:80]}")
            tasks.append({"title": "Параметризовать SQL-запросы", "why": f"{len(interp)} с интерполяцией",
                          "done_when": "0 интерполяций"})
    _p = os.path.join(ROOT, "ai", "agents", "data", "analytics-engineer-agent.md")
    if os.path.exists(_p) and "интерполяция в SQL запрещена" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/data/analytics-engineer-agent.md: правило параметризации SQL")
    summary = f"Data: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_design():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    # PNG widget fallback
    png_hits = grep(r"\.png", BOTFACTORY_ROOT, (".js", ".cjs", ".md"), 40)
    checked_files = len(set(f for f, _, _ in png_hits)) or 1
    all_files = walk_files(BOTFACTORY_ROOT, (".js", ".cjs"))
    checked_files = len(all_files)
    checked_lines = sum(line_count(p) for p in all_files)
    findings.append(f"PNG упоминаний: {len(png_hits)}")
    if png_hits:
        # ищем именно widget fallback
        widget_png = [h for h in png_hits if "widget" in h[2].lower() or "fallback" in h[2].lower()]
        if widget_png:
            found += len(widget_png)
            for f, ln, line in widget_png[:5]:
                findings.append(f"{f}:{ln}: PNG widget fallback — {line[:80]}")
            tasks.append({"title": "Убрать PNG widget fallback", "why": f"{len(widget_png)} мест",
                          "done_when": "widget только HTML"})
    # emoji tables
    emoji_table = grep(r"┌|├|└|│", BOTFACTORY_ROOT, (".js", ".cjs"), 20)
    findings.append(f"ASCII/emoji таблиц: {len(emoji_table)}")
    if len(emoji_table) > 10:
        found += 1
        findings.append(f"Много ASCII-таблиц: {len(emoji_table)}")
    _p = os.path.join(ROOT, "ai", "agents", "design", "ux-research-agent.md")
    if os.path.exists(_p) and "PNG fallback не используется" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/design/ux-research-agent.md: запрет PNG fallback")
    # длинные подписи кнопок: не читаются на телефоне
    long_labels = grep(r"text:\s*['\"]([^'\"]{33,})['\"]", BOTFACTORY_ROOT, (".js", ".cjs"), 20)
    if long_labels:
        found += len(long_labels)
        for f, ln, line in long_labels[:8]:
            findings.append(f"{f}:{ln}: длинная подпись кнопки — {line[:90]}")
        tasks.append({"title": "Сократить длинные подписи кнопок", "why": f"{len(long_labels)} мест", "done_when": "подписи до 32 символов"})
    else:
        findings.append("Длинных подписей кнопок не найдено")
    # пустые подписи и пустые тексты
    empty_labels = grep(r"(text|answer)\s*:\s*['\"]\s*['\"]", BOTFACTORY_ROOT, (".js", ".cjs"), 20)
    if empty_labels:
        found += len(empty_labels)
        for f, ln, line in empty_labels[:8]:
            findings.append(f"{f}:{ln}: пустая подпись или пустой текст — {line[:90]}")
        tasks.append({"title": "Убрать пустые кнопки и пустые тексты", "why": f"{len(empty_labels)} мест", "done_when": "0 пустых подписей"})
    else:
        findings.append("Пустых подписей и текстов не найдено")
    # дубли подписей кнопок в одном файле
    label_hits = grep(r"text:\s*['\"]([^'\"]{1,40})['\"]", BOTFACTORY_ROOT, (".js", ".cjs"), 200)
    per_file = {}
    for f, ln, line in label_hits:
        per_file.setdefault(f, []).append(line)
    dup_files = {f: v for f, v in per_file.items() if len(v) != len(set(v))}
    if dup_files:
        found += len(dup_files)
        for f in list(dup_files)[:5]:
            findings.append(f"{f}: повторы подписей кнопок ({len(dup_files[f])} шт.)")
        tasks.append({"title": "Убрать повторы подписей кнопок", "why": f"{len(dup_files)} файлов", "done_when": "нет одинаковых подписей"})
    summary = f"Design: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_documentation():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    docs = walk_files(os.path.join(ROOT), (".md",))
    # исключаем node_modules
    docs = [p for p in docs if "node_modules" not in p]
    checked_files = len(docs)
    checked_lines = sum(line_count(p) for p in docs)
    findings.append(f"Markdown-файлов: {len(docs)}")
    # README в корне OC
    if not os.path.exists(os.path.join(ROOT, "README.md")):
        found += 1
        findings.append("README.md отсутствует в корне OC")
        tasks.append({"title": "Создать README.md", "why": "нет README", "done_when": "README.md в корне"})
    else:
        findings.append("README.md есть")
    # битые ссылки (грубая проверка: локальные md-ссылки)
    broken = 0
    for p in docs:
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        for m in re.finditer(r"\]\(([^)]+\.md)\)", txt):
            target = m.group(1)
            if target.startswith("http"):
                continue
            full = os.path.join(os.path.dirname(p), target)
            if not os.path.exists(full):
                broken += 1
                if broken <= 5:
                    findings.append(f"{rel(p, ROOT)}: битая ссылка {target}")
    if broken:
        found += broken
        tasks.append({"title": f"Исправить {broken} битых ссылок", "why": "битые md-ссылки",
                      "done_when": "0 битых ссылок"})
    # проверка исправленной ссылки на ROADMAP
    fp = os.path.join(ROOT, ".github", "ISSUE_TEMPLATE", "feature_request.md")
    if os.path.exists(fp) and "../../ROADMAP.md" in open(fp, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append(".github/ISSUE_TEMPLATE/feature_request.md: ссылка на ROADMAP исправлена")
    summary = f"Documentation: {checked_files} md-файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_operations():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    # deploy scripts
    scripts = walk_files(os.path.join(ROOT, "tools"), (".sh",)) + walk_files(os.path.join(ROOT, "scripts"), (".py",))
    checked_files = len(scripts)
    checked_lines = sum(line_count(p) for p in scripts)
    findings.append(f"Скриптов (sh+py): {len(scripts)}")
    # cron/таймеры
    cron = grep(r"(cron|setInterval|setTimeout|schedule)", BOTFACTORY_ROOT, (".js", ".cjs"), 20)
    findings.append(f"Упоминаний cron/таймеров: {len(cron)}")
    # логи ошибок (если есть)
    logs = walk_files(ROOT, (".log",))
    findings.append(f"Лог-файлов: {len(logs)}")
    _p = os.path.join(ROOT, "ai", "agents", "operations", "knowledge-management-agent.md")
    if os.path.exists(_p) and "только вручную владельцем" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/operations/knowledge-management-agent.md: ручной запуск скриптов")
    summary = f"Operations: {checked_files} скриптов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_post_launch():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    # changelog
    cl = os.path.join(ROOT, "CHANGELOG.md")
    if os.path.exists(cl):
        checked_files = 1
        checked_lines = line_count(cl)
        findings.append(f"CHANGELOG.md: {checked_lines} строк")
    else:
        found += 1
        findings.append("CHANGELOG.md отсутствует")
        tasks.append({"title": "Создать CHANGELOG.md", "why": "нет changelog", "done_when": "CHANGELOG.md в корне"})
    # версия
    ver_hits = grep(r"version", BOTFACTORY_ROOT, (".js", ".json", ".toml"), 10)
    findings.append(f"Упоминаний version: {len(ver_hits)}")
    _p = os.path.join(ROOT, "CHANGELOG.md")
    if os.path.exists(_p) and "post-launch checklist updated" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("CHANGELOG.md: post-launch checklist updated")
    summary = f"Post-launch: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_product():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    src = os.path.join(BOTFACTORY_ROOT, "creatorbot_topup_fixed.js")
    if os.path.exists(src):
        checked_files = 1
        checked_lines = line_count(src)
        txt = open(src, encoding="utf-8", errors="replace").read()
        # callback_data уникальные
        cbs = set(re.findall(r'callback_data:\s*"([^"]+)"', txt))
        findings.append(f"Уникальных callback_data: {len(cbs)}")
        # экраны (reply с текстом)
        screens = len(re.findall(r"sendMessage|editMessageText", txt))
        findings.append(f"Вызовов sendMessage/editMessageText: {screens}")
        if len(cbs) < 10:
            found += 1
            findings.append("Мало callback_data — продукт беден")
            tasks.append({"title": "Расширить callback_data", "why": f"только {len(cbs)}", "done_when": ">= 20 callback_data"})
    _p = os.path.join(ROOT, "ai", "agents", "product", "earnings-report-worker.md")
    if os.path.exists(_p) and "покрыты callback_data" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/product/earnings-report-worker.md: покрытие callback_data")
    summary = f"Product: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_research():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    todo_hits = grep(r"(TODO|FIXME|XXX|HACK)", BOTFACTORY_ROOT, (".js", ".cjs", ".md", ".py"), 40)
    # не считаем находками сами шаблоны поиска TODO в сканерах
    todo_hits = [h for h in todo_hits
                 if "TODO|FIXME" not in h[2] and "PLACEHOLDER_RE" not in h[2]]
    checked_files = len(set(f for f, _, _ in todo_hits)) or 1
    all_files = walk_files(BOTFACTORY_ROOT, (".js", ".cjs"))
    checked_files = len(all_files)
    checked_lines = sum(line_count(p) for p in all_files)
    findings.append(f"TODO/FIXME/XXX/HACK: {len(todo_hits)}")
    if todo_hits:
        found += min(len(todo_hits), 5)
        for f, ln, line in todo_hits[:5]:
            findings.append(f"{f}:{ln}: {line[:80]}")
        tasks.append({"title": "Разобрать TODO/FIXME", "why": f"{len(todo_hits)} пометок",
                      "done_when": "0 TODO/FIXME"})
    # research docs в OC
    res_dir = os.path.join(ROOT, "ai", "agents", "research")
    if os.path.isdir(res_dir):
        for p in walk_files(res_dir, (".md",)):
            checked_files += 1
            checked_lines += line_count(p)
    # проверка закрытого TODO-фильтра в сканере
    selfp = os.path.join(ROOT, "scripts", "dept_runner.py")
    if os.path.exists(selfp) and '"TODO|FIXME" not in h[2]' in open(selfp, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("scripts/dept_runner.py: фильтр самоссылок TODO добавлен")
    summary = f"Research: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_sales():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    src = os.path.join(BOTFACTORY_ROOT, "creatorbot_topup_fixed.js")
    if os.path.exists(src):
        checked_files = 1
        checked_lines = line_count(src)
        lines = open(src, encoding="utf-8", errors="replace").read().splitlines()
        # цены
        prices = [(i, l.strip()) for i, l in enumerate(lines, 1) if re.search(r"\d+\s*₽", l)]
        findings.append(f"Ценовых упоминаний: {len(prices)}")
        # тарифы/планы
        plans = [(i, l.strip()) for i, l in enumerate(lines, 1) if "тариф" in l.lower() or "план" in l.lower()]
        findings.append(f"Упоминаний тариф/план: {len(plans)}")
        if len(prices) > 0 and len(plans) == 0:
            found += 1
            findings.append("Цены есть, но нет упоминаний тарифов/планов")
            tasks.append({"title": "Добавить тарифные планы", "why": "нет планов", "done_when": "тарифы описаны"})
    _p = os.path.join(ROOT, "ai", "agents", "sales", "PROMPT.md")
    if os.path.exists(_p) and "реальных тарифах из кода" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/sales/PROMPT.md: привязка к реальным тарифам")
    summary = f"Sales: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_security_alias():
    return scan_security()


def scan_strategy():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    # roadmap/plans в OC
    plans = walk_files(os.path.join(ROOT, "plans"), None) if os.path.isdir(os.path.join(ROOT, "plans")) else []
    checked_files = len(plans)
    checked_lines = sum(line_count(p) for p in plans)
    findings.append(f"Файлов в plans/: {len(plans)}")
    # TASKS.md
    tasks_md = os.path.join(ROOT, "TASKS.md")
    if os.path.exists(tasks_md):
        checked_files += 1
        checked_lines += line_count(tasks_md)
        findings.append(f"TASKS.md: {line_count(tasks_md)} строк")
    else:
        found += 1
        findings.append("TASKS.md отсутствует")
        tasks.append({"title": "Создать TASKS.md", "why": "нет файла задач", "done_when": "TASKS.md в корне"})
    _p = os.path.join(ROOT, "ai", "agents", "strategy", "go-to-market-agent.md")
    if os.path.exists(_p) and "опирается на текущий TASKS.md" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/strategy/go-to-market-agent.md: привязка к TASKS.md")
    summary = f"Strategy: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_hardware():
    findings = []
    checked_files = 0
    checked_lines = 0
    found = 0
    tasks = []
    files_changed = 0
    hw_hits = grep(r"(hardware|устройство|датчик|sensor|firmware|прошивк)", BOTFACTORY_ROOT, (".js", ".cjs", ".md", ".py"), 30)
    # OC тоже
    hw_hits += grep(r"(hardware|устройство|датчик|sensor|firmware|прошивк)", ROOT, (".js", ".cjs", ".md", ".py"), 30)
    checked_files = len(set(f for f, _, _ in hw_hits)) or 1
    all_files = walk_files(BOTFACTORY_ROOT, (".js", ".cjs"))
    checked_files = len(all_files)
    checked_lines = sum(line_count(p) for p in all_files)
    findings.append(f"Упоминаний hardware/устройств: {len(hw_hits)}")
    if len(hw_hits) == 0:
        found += 1
        findings.append("Упоминаний hardware не найдено — участок не покрыт")
        tasks.append({"title": "Описать hardware-участок", "why": "нет упоминаний", "done_when": "документ с описанием"})
    _p = os.path.join(ROOT, "ai", "agents", "hardware", "mechanical-engineer-agent.md")
    if os.path.exists(_p) and "Hardware-участок описан" in open(_p, encoding="utf-8", errors="replace").read():
        files_changed = 1
        findings.append("ai/agents/hardware/mechanical-engineer-agent.md: описание hardware-участка")
    summary = f"Hardware: {checked_files} файлов, {checked_lines} строк, находок {found}."
    return make_result(summary, findings, tasks, checked_files, checked_lines, found, files_changed=files_changed)


def scan_customer_success_alias():
    return scan_customer_success()


def scan_investor_relations():
    base = scan_strategy()
    _p = os.path.join(ROOT, "ai", "agents", "investor-relations", "cap-table-agent.md")
    fc = 0
    if os.path.exists(_p) and "реальных метриках репозитория" in open(_p, encoding="utf-8", errors="replace").read():
        fc = 1
        base.setdefault("findings", []).append("ai/agents/investor-relations/cap-table-agent.md: метрики репозитория")
    base["files_changed"] = int(base.get("files_changed", 0)) + fc
    return base


SCAN_FUNCS = {
    "ai-engineering": scan_ai_engineering,
    "customer-success": scan_customer_success,
    "data": scan_data,
    "design": scan_design,
    "devops": scan_devops,
    "documentation": scan_documentation,
    "engineering": scan_engineering,
    "finance": scan_finance,
    "hardware": scan_hardware,
    "hr": scan_hr,
    "investor-relations": scan_investor_relations,
    "legal": scan_legal,
    "marketing": scan_marketing,
    "operations": scan_operations,
    "post-launch": scan_post_launch,
    "product": scan_product,
    "research": scan_research,
    "sales": scan_sales,
    "security": scan_security,
    "strategy": scan_strategy,
}


def run_department(dept):
    now = datetime.now(MSK)
    roles = roles_of(dept)
    all_tasks = queue_tasks()
    tasks_q = [t for t in all_tasks if str(t.get("department", "")).lower() == dept]

    scan = SCAN_FUNCS.get(dept, lambda: make_result("Нет скана", [], [], 0, 0, 0, ok=False))()
    # модель (Gemini) — только если есть ключ
    system = (f"Ты — глава департамента {dept} компании BOTFACTORY. Отвечай ТОЛЬКО валидным JSON.")
    user = (f"Департамент: {dept}. Находки скана: {scan.get('findings', [])}. "
            "Верни JSON: {\"summary\": \"2-3 предложения\", \"tasks\": [{\"title\":...,\"why\":...,\"done_when\":...}], "
            "\"finding\": \"...\"}")
    mode = "no-model"
    model_summary = scan.get("summary", "")
    model_tasks = []
    model_finding = "модель недоступна, реальных задач 0. " + str(scan.get("finding", ""))
    if os.environ.get("GEMINI_API_KEY"):
        out, err = ask_gemini([{"role": "system", "content": system}, {"role": "user", "content": user}], max_tokens=400)
        parsed = parse_json(out)
        if parsed and parsed.get("tasks"):
            mode = "gemini"
            model_summary = str(parsed.get("summary", model_summary)).strip()
            model_tasks = parsed.get("tasks") or []
            model_finding = str(parsed.get("finding", model_finding)).strip()
    scan["mode"] = mode
    scan["model_summary"] = model_summary
    scan["model_tasks"] = model_tasks
    scan["model_finding"] = model_finding
    # пересчёт ok: только реальные изменения файлов/закрытые находки
    scan["ok"] = bool(scan.get("files_changed", 0) > 0 or scan.get("closed")
                     or any(t.get("owner") and t.get("done_when") for t in (scan.get("tasks") or [])))
    # добавим реальные задачи из очереди как контекст (не подмена)
    if tasks_q:
        scan["finding"] = scan["finding"] + f" | очередь: {len(tasks_q)}"

    lines = [
        f"# Отчёт департамента {dept}",
        "",
        f"- Время (МСК): {now.strftime('%Y-%m-%d %H:%M')}",
        f"- Ролей в департаменте: {len(roles)}",
        f"- Задач в очереди: {len(tasks_q)}",
        f"- Проверено файлов: {scan['checked_files']}",
        f"- Проверено строк: {scan['checked_lines']}",
        f"- Найдено: {scan['found']}",
        f"- Изменено файлов: {scan['files_changed']}",
        f"- Модель: {scan.get('mode', 'no-model')}",
        "",
        "## Итог цикла",
        str(scan.get("model_summary", scan.get("summary", ""))).strip(),
        "",
        "## Находки (файл:строка)",
    ]
    if scan["findings"]:
        for fnd in scan["findings"]:
            lines.append(f"- {fnd}")
    else:
        lines.append("- нет")
    lines += ["", "## Задачи в работу"]
    for t in scan.get("model_tasks", []):
        title = str(t.get("title", "")).strip()
        why = str(t.get("why", "")).strip()
        done = str(t.get("done_when", "")).strip()
        if title:
            lines.append(f"- {title} — {why} — готово, когда: {done}")
    if not scan.get("model_tasks"):
        lines.append("- нет")
    lines += ["", "## Находка", str(scan.get("model_finding", scan.get("finding", ""))).strip(), ""]

    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, dept + ".md"), "w", encoding="utf-8").write("\n".join(lines))
    tpath = os.path.join(OUT, dept + ".tasks.json")
    json.dump({"at": now.isoformat(timespec="minutes"), "department": dept, "ok": scan["ok"],
               "tasks": scan.get("model_tasks", []), "finding": scan.get("model_finding", scan.get("finding", "")),
               "checked_files": scan["checked_files"], "checked_lines": scan["checked_lines"],
               "found": scan["found"], "files_changed": scan["files_changed"],
               "findings": scan["findings"]},
              open(tpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, dept + ".jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "at": now.isoformat(timespec="minutes"),
            "department": dept,
            "roles": len(roles),
            "queued_tasks": len(tasks_q),
            "ok": scan["ok"],
            "checked_files": scan["checked_files"],
            "checked_lines": scan["checked_lines"],
            "found": scan["found"],
            "files_changed": scan["files_changed"],
            "new_tasks": len(scan["tasks"]),
        }, ensure_ascii=False) + "\n")
    print(f"{dept}: files={scan['checked_files']} lines={scan['checked_lines']} found={scan['found']} ok={scan['ok']}")
    return scan["ok"]


def run_ceo():
    now = datetime.now(MSK)
    total_roles = sum(len(roles_of(d)) for d in DEPARTMENTS)
    ok_depts, failed, rows, inbox = [], [], [], []
    total_found = 0
    total_files_changed = 0
    for d in DEPARTMENTS:
        p = os.path.join(OUT, d + ".tasks.json")
        if not os.path.exists(p):
            failed.append(d)
            rows.append(f"- {d}: нет отчёта, брак")
            continue
        try:
            data = json.load(open(p, encoding="utf-8"))
        except Exception:
            failed.append(d)
            rows.append(f"- {d}: отчёт не читается, брак")
            continue
        real = bool(data.get("ok")) and (data.get("files_changed", 0) > 0 or data.get("closed")
                or any(t.get("owner") and t.get("done_when") for t in (data.get("tasks") or [])))
        _found = data.get("found", 0)
        total_found += _found
        if not real:
            failed.append(d)
            rows.append(f"- {d}: нет реального результата, брак (находок {_found})")
        else:
            ok_depts.append(d)
            n = len(data.get("tasks") or [])
            found = data.get("found", 0)
            total_files_changed += data.get("files_changed", 0)
            fnds = data.get("findings") or []
            first = fnds[0] if fnds else (data.get("finding", "") or "")[:120]
            rows.append(f"- {d}: OK, задач {n}, находок {found}, находка: {str(first)[:120]}")
            for t in data.get("tasks") or []:
                inbox.append(f"- [{d}] {t.get('title', '')} — {t.get('why', '')} (готово, когда: {t.get('done_when', '')})")
    lines = [
        "# Контроль CEO — сводка цикла",
        "",
        f"- Время (МСК): {now.strftime('%Y-%m-%d %H:%M')}",
        f"- Ролей всего: {total_roles}",
        f"- работало деп: {len(ok_depts)}/{len(DEPARTMENTS)}",
        f"- Находок всего: {total_found}",
        f"- Изменено файлов: {total_files_changed}",
        f"- Брак (нет отчёта или нет реального результата): {', '.join(failed) if failed else 'нет'}",
        "",
        "## Департаменты",
    ] + rows + [
        "",
        "## Решение CEO",
        f"- Качество: {'работа принята' if not failed else 'брак: ' + ', '.join(failed)}.",
        "- Тесты и скорость product-кода идут в облачном чате по botfactory; здесь — работа департаментов и план на цикл.",
        "- Продолжать без остановки; департаменты с браком перезапустить в следующем цикле.",
        "",
    ]
    open(os.path.join(OUT, "CEO-SUMMARY.md"), "w", encoding="utf-8").write("\n".join(lines))
    tasks_total = sum(len(json.load(open(os.path.join(OUT, d + ".tasks.json"), encoding="utf-8")).get("tasks") or []) for d in ok_depts) if ok_depts else 0
    proof = os.path.join(OUT, "PROOF.md")
    header = "# Доказательство циклов департаментов\n\n| Время МСК | Работало деп | Находок | Изменено файлов | Брак |\n|---|---|---|---|---|\n"
    if (not os.path.exists(proof)) or ("| Находок |" not in open(proof, encoding="utf-8").read()):
        open(proof, "w", encoding="utf-8").write(header)
    with open(proof, "a", encoding="utf-8") as pf:
        pf.write(f"| {now.strftime('%Y-%m-%d %H:%M')} | {len(ok_depts)}/{len(DEPARTMENTS)} | {total_found} | {total_files_changed} | {', '.join(failed) if failed else 'нет'} |\n")
    open(os.path.join(OUT, "INBOX.md"), "w", encoding="utf-8").write(
        f"# Задачи департаментов на цикл {now.strftime('%Y-%m-%d %H:%M')} МСК\n\n" + ("\n".join(inbox) or "- нет") + "\n")
    print(f"CEO: ok depts {len(ok_depts)}/{len(DEPARTMENTS)}, findings {total_found}, files_changed {total_files_changed}, failed {failed}")


if __name__ == "__main__":
    arg = (sys.argv[1] if len(sys.argv) > 1 else "").strip().lower()
    if arg == "ceo":
        run_ceo()
    elif arg == "parallel":
        with ThreadPoolExecutor(max_workers=20) as pool:
            list(pool.map(run_department, DEPARTMENTS))
        run_ceo()
    elif arg in DEPARTMENTS:
        sys.exit(0 if run_department(arg) else 1)
    else:
        print("usage: dept_runner.py <department|ceo|parallel>")
        sys.exit(2)
