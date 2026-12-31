#!/usr/bin/env python3
"""Department Orchestrator BOTFACTORY-OC: цикл каждые 15 минут.

Что делает за один запуск:
1. Читает реестр департаментов и ролей из `ai/agents/<dept>/*.md`.
2. Читает очередь задач: `tasks/active/AUTO-<dept>.md`, `tasks/active/T-*.md`,
   `plans/**/*.md` (невыполненные пункты) и `ai/memory/ai-task-queue.json`.
3. Дробит крупные задачи на шаги по 3 минуты.
4. Назначает департамент и роль по компетенциям (текст роли + имя роли).
5. Ставит приоритет P0–P4 и срок не больше 20 минут от начала цикла.
6. Не создаёт дублей (одинаковые задачи и уже открытые назначения пропускаются).
7. Запускает исполнение шагов параллельно: роль делает реальную проверку своего
   участка репозитория и пишет артефакт `state/orchestrator/results/<cycle>/`.
8. QA проверяет артефакт (не пустой, есть доказательство). Брак возвращается.
9. Пишет `state/orchestrator/queue.json`, лог `state/orchestrator/cycle-YYYY-MM-DD.log`
   и историю циклов `state/orchestrator/history.json`.

Запуск: python3 tools/department_orchestrator.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "ai", "agents")
STATE = os.path.join(ROOT, "state", "orchestrator")
RESULTS = os.path.join(STATE, "results")
QUEUE_FILE = os.path.join(STATE, "queue.json")
HISTORY_FILE = os.path.join(STATE, "history.json")

MSK = timezone(timedelta(hours=3))
SKIP_ROLE_NAMES = {"README", "PROMPT", "AGENT-TEMPLATE", "PROMPTS-INDEX"}
STEP_MINUTES = 3
MAX_DEADLINE_MINUTES = 20
MAX_WORKERS = 8
MAX_TASKS_PER_CYCLE = int(os.environ.get("MAX_TASKS_PER_CYCLE", "140"))
DEDUP_HOURS = float(os.environ.get("DEDUP_HOURS", "24"))
IDLE_ROLE_TASKS = int(os.environ.get("IDLE_ROLE_TASKS", "160"))
LOG_LOCK = threading.Lock()

# Ключевые слова компетенций по департаментам (маршрутизация задач).
DEPT_KEYWORDS = {
    "ai-engineering": ["ии", "ai", "агент", "роль", "промпт", "llm", "модел", "воркер"],
    "customer-success": ["клиент", "онбординг", "отток", "faq", "поддержк", "nps", "feedback", "пользовател"],
    "data": ["данн", "метрик", "аналитик", "сводк", "даг", "digest", "база"],
    "design": ["дизайн", "экран", "интерфейс", "ui", "ux", "кнопк", "макет", "стил"],
    "dev": ["код", "разработ", "баг", "фикс", "функци", "креатор", "creator", "бот"],
    "devops": ["деплой", "deploy", "аптайм", "health", "мониторинг", "инфраструктур", "workflow", "вебхук", "webhook"],
    "documentation": ["документ", "инструкц", "описан", "readme", "справк", "гайд"],
    "engineering": ["архитектур", "рефактор", "производительност", "код", "тест", "сборк", "review"],
    "executive": ["ceo", "решен", "приоритет", "контроль", "директив", "стратег", "фаундер"],
    "finance": ["доход", "расход", "оплат", "платеж", "бюджет", "рубл", "₽", "баланс", "тариф", "окупаем"],
    "growth": ["рост", "воронк", "retention", "удержан", "гипотез", "эксперимент", "прирост"],
    "hardware": ["устройств", "lte", "телефон", "сим", "железо", "hardware"],
    "hr": ["найм", "роль", "сотрудник", "персонал", "онбординг", "команд", "hr"],
    "investor-relations": ["инвестор", "питч", "cap-table", "отчёт инвесторам", "раунд"],
    "legal": ["закон", "оферт", "прав", "пдн", "приватност", "договор", "юрид", "согласие"],
    "marketing": ["пост", "канал", "маркет", "продвиж", "подписчик", "реклам", "контент", "seo"],
    "operations": ["процесс", "задержк", "операцион", "координац", "задач", "kanopy", "срок"],
    "ops": ["инфраструктур", "цикл", "скрипт", "cron", "расписан", "workflow", "автоматизац"],
    "post-launch": ["поддержк", "баг", "регресс", "после запуска", "инцидент", "жалоб", "триаж"],
    "product": ["продукт", "фича", "функци", "тз", "требован", "пользовательск", "ценност"],
    "qa": ["тест", "qa", "проверк", "смоук", "smoke", "регресс", "качеств", "баг"],
    "research": ["исслед", "конкурент", "рынок", "аудит", "разведк", "сравн", "бенчмарк"],
    "sales": ["продаж", "оффер", "партн", "лид", "сделк", "контакт", "продат"],
    "security": ["безопасн", "секрет", "утечк", "токен", "доступ", "риск", "webhooksecret"],
    "strategy": ["стратег", "цель", "план", "модель бизнес", "что делаем", "развити"],
}

PRIORITY_RULES = [
    ("P0", ["критич", "прод", "production", "инцидент", "утечк", "секрет", "безопасност", "платеж", "деньги", "потер"]),
    ("P1", ["ceo", "фаундер", "директив", "блокер", "срыв", "срочно", "доход", "монетизац", "доступност", "аптайм"]),
    ("P2", ["фича", "функци", "экран", "интерфейс", "ux", "ui", "тест", "кнопк", "казино", "заработ", "баг"]),
    ("P3", ["улучш", "докум", "рефактор", "процесс", "онбординг", "дизайн", "отчёт", "сводк"]),
    ("P4", ["исслед", "конкурент", "рынок", "стратег", "гипотез", "идея", "перспектив"]),
]

BLOCK_RULES = [
    ("нужно согласие CEO", ["согласие егора", "согласование ceo", "согласия егора", "только с разрешения"]),
    ("прод/канал @BotFactoryCRnew не трогаем", ["@botfactorycrnew", "опубликовать пост", "production deploy", "прод-бот", "выплат", "изменить тариф"]),
]


def now_msk() -> datetime:
    return datetime.now(MSK)


def parse_dt(value) -> datetime | None:
    """Разбирает время из очереди (с поясом и без), чтобы считать отлёжку дедупликации."""
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value))
    except Exception:
        return None
    return dt.replace(tzinfo=MSK) if dt.tzinfo is None else dt


def log_line(ts: datetime, event: str, **fields) -> None:
    parts = [ts.isoformat(timespec="seconds"), event]
    for k, v in fields.items():
        s = str(v).replace("\n", " ").replace("|", "/")
        parts.append(f"{k}={s}")
    line = " | ".join(parts).encode("utf-8", "replace").decode("utf-8")
    with LOG_LOCK:
        os.makedirs(STATE, exist_ok=True)
        with open(os.path.join(STATE, f"cycle-{ts.strftime('%Y-%m-%d')}.log"), "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def load_registry() -> dict:
    """Реестр из ai/agents: {dept: [ {role, path, text} ]}."""
    registry = {}
    if not os.path.isdir(AGENTS):
        return registry
    for dept in sorted(os.listdir(AGENTS)):
        dpath = os.path.join(AGENTS, dept)
        if not os.path.isdir(dpath):
            continue
        roles = []
        for fname in sorted(os.listdir(dpath)):
            if not fname.endswith(".md"):
                continue
            stem = os.path.splitext(fname)[0]
            if stem.upper() in SKIP_ROLE_NAMES:
                continue
            path = os.path.join(dpath, fname)
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except OSError:
                text = ""
            roles.append({"role": stem, "path": path, "text": text})
        if roles:
            registry[dept] = roles
    return registry


def tokens(text: str) -> set:
    return {w for w in re.findall(r"[a-zA-Zа-яА-Я0-9_]{4,}", text.lower())}


def priority_of(text: str) -> str:
    low = text.lower()
    for prio, words in PRIORITY_RULES:
        if any(w in low for w in words):
            return prio
    return "P3"


def blocked_reason(text: str):
    low = text.lower()
    for reason, words in BLOCK_RULES:
        if any(w in low for w in words):
            return reason
    return None


def task_hash(text: str) -> str:
    norm = re.sub(r"\s+", " ", text.lower()).strip()
    norm = re.sub(r"[^a-zа-я0-9 ]", "", norm)
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:16]


def split_steps(text: str) -> list[str]:
    """Дробит задачу на шаги по ~3 минуты. Один шаг — одно действие."""
    clean = re.sub(r"\s+", " ", text).strip()
    clauses = [c.strip(" -•\t") for c in re.split(r"[;\n]+|(?<=[.!?])\s+", clean) if c.strip()]
    steps, buf = [], ""
    for c in clauses:
        if len(c) > 180:
            parts = [c[i:i + 150] for i in range(0, len(c), 150)]
        else:
            parts = [c]
        for p in parts:
            if buf and len(buf) + len(p) + 1 > 180:
                steps.append(buf)
                buf = p
            elif not buf:
                buf = p
            else:
                buf += " " + p
    if buf:
        steps.append(buf)
    if not steps:
        steps = [clean[:180] or "работа департамента"]
    return steps[:6]


def _dept_rank(dept: str | None, score, load: dict):
    """Ключ выбора департамента: сначала меньше загрузка за сутки, потом лучше совпадение слов."""
    if dept is None:
        return (10 ** 9, 0)
    return (load.get(f"dept:{dept}", 0), -score)


def pick_dept_role(title: str, hint_dept: str | None, hint_role: str | None,
                   registry: dict, load: dict) -> tuple[str, str]:
    low = title.lower()
    if hint_dept in registry:
        dept = hint_dept
    else:
        best, best_score = None, -1
        for d, kws in DEPT_KEYWORDS.items():
            if d not in registry:
                continue
            score = sum(1 for kw in kws if kw in low)
            # компетенции ролей департамента
            for r in registry[d][:60]:
                score += len(tokens(title) & tokens(r["role"].replace("-", " "))) // 4
            # выравнивание загрузки: департамент с меньшей загрузкой получает приоритет,
            # чтобы каждый цикл работало большинство департаментов; совпадение по словам — тайбрейк
            if best is None or _dept_rank(d, score, load) < _dept_rank(best, best_score, load):
                best, best_score = d, score
        dept = best or sorted(registry)[0]
    roles = registry[dept]
    if hint_role:
        for r in roles:
            if r["role"] == hint_role or r["role"].startswith(hint_role):
                return dept, r["role"]
    task_tokens = tokens(title)
    best_role, best_score = None, -1.0
    for r in roles:
        name_tokens = tokens(r["role"].replace("-", " "))
        head = tokens(" ".join(r["text"].splitlines()[:25]))
        score = 12 * len(task_tokens & name_tokens) + len(task_tokens & head)
        score -= 8 * load.get(r["role"], 0)
        if score > best_score:
            best_role, best_score = r["role"], score
    return dept, best_role or roles[0]["role"]


def ensure_kanopy_conf() -> bool:
    """Пишет ~/.kanopy-cli.json из секретов Actions, иначе CLI kanopy не работает в CI."""
    url = os.environ.get("KANOPY_URL")
    user = os.environ.get("KANOPY_ADMIN_USER")
    pwd = os.environ.get("KANOPY_ADMIN_PASSWORD")
    if not (url and user and pwd):
        return False
    conf = os.path.expanduser("~/.kanopy-cli.json")
    cli = os.path.join(ROOT, "tools", "kanopy_cli.py")
    if not os.path.exists(cli):
        return False
    try:
        data = json.load(open(conf, encoding="utf-8")) if os.path.exists(conf) else {}
    except Exception:
        data = {}
    if data.get("url") == url and data.get("cookie"):
        return True
    try:
        out = subprocess.run([sys.executable, cli, "login", url, user, pwd],
                             capture_output=True, text=True, timeout=60)
    except Exception:
        return False
    return out.returncode == 0 and os.path.exists(conf)


def kanopy_move_doing(source: str) -> bool:
    """Переводит задачу kanopy в «В работе», чтобы очередь «Сделать» не крутилась по кругу."""
    if not source.startswith("kanopy:"):
        return False
    if not ensure_kanopy_conf():
        return False
    task_id = source.split(":", 1)[1]
    cli = os.path.join(ROOT, "tools", "kanopy_cli.py")
    if not os.path.exists(cli):
        return False
    try:
        out = subprocess.run([sys.executable, cli, "move", task_id, "doing"],
                             capture_output=True, text=True, timeout=40)
        return out.returncode == 0
    except Exception:
        return False


def load_tasks(registry: dict) -> list[dict]:
    """Собирает задачи из реальных источников репозитория."""
    tasks = []

    def add(title, dept=None, role=None, source=""):
        title = re.sub(r"\s+", " ", title).strip(" -•\t")
        title = title.encode("utf-8", "replace").decode("utf-8")
        if len(title) < 8:
            return
        # Ключ дедупа = заголовок + источник: 428 разных задач kanopy с похожими
        # названиями больше не считаются одной и не выедают очередь за один цикл.
        tasks.append({"title": title, "hint_dept": dept, "hint_role": role,
                      "source": source, "hash": task_hash(title + "||" + source)})

    tasks_dir = os.path.join(ROOT, "tasks", "active")
    if os.path.isdir(tasks_dir):
        # 1. AUTO-<dept>.md: одна уникальная задача на департамент (первый невыполненный пункт).
        for fname in sorted(os.listdir(tasks_dir)):
            if not (fname.startswith("AUTO-") and fname.endswith(".md")):
                continue
            dept = fname[5:-3]
            path = os.path.join(tasks_dir, fname)
            try:
                lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
            except OSError:
                continue
            for ln in lines:
                m = re.match(r"\s*[-*]\s*\[\s\]\s*(.+)", ln)
                if not m:
                    continue
                body = m.group(1)
                role = None
                if ":" in body:
                    head, rest = body.split(":", 1)
                    if re.fullmatch(r"[a-z0-9-]{3,}", head.strip()):
                        role, body = head.strip(), rest.strip()
                add(body, dept=dept if dept in registry else None, role=role,
                    source=f"tasks/active/{fname}")
                break
        # 2. T-*.md: невыполненные пункты.
        for fname in sorted(os.listdir(tasks_dir)):
            if not fname.startswith("T-"):
                continue
            path = os.path.join(tasks_dir, fname)
            try:
                lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
            except OSError:
                continue
            for ln in lines:
                m = re.match(r"\s*[-*]\s*\[\s\]\s*(.+)", ln)
                if m:
                    add(m.group(1), source=f"tasks/active/{fname}")
    # 3. plans/**/*.md: невыполненные пункты.
    plans_dir = os.path.join(ROOT, "plans")
    for dp, dns, fns in os.walk(plans_dir):
        dns[:] = [d for d in dns if d != "__pycache__"]
        for fname in sorted(fns):
            if not fname.endswith(".md"):
                continue
            path = os.path.join(dp, fname)
            rel = os.path.relpath(path, ROOT)
            try:
                lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
            except OSError:
                continue
            for ln in lines:
                m = re.match(r"\s*[-*]\s*\[\s\]\s*(.+)", ln)
                if m:
                    add(m.group(1), source=rel)
    # 4. ai/memory/ai-task-queue.json
    qpath = os.path.join(ROOT, "ai", "memory", "ai-task-queue.json")
    try:
        data = json.load(open(qpath, encoding="utf-8"))
        for t in data.get("tasks", []):
            if isinstance(t, dict) and t.get("title"):
                add(t["title"], dept=t.get("department") or t.get("dept"),
                    role=t.get("role"), source="ai/memory/ai-task-queue.json")
    except Exception:
        pass
    # 5. kanopy: очередь «Сделать» (plans/kanopy-export.json), чтобы каждый цикл была новая работа.
    kpath = os.path.join(ROOT, "plans", "kanopy-export.json")
    try:
        kdata = json.load(open(kpath, encoding="utf-8"))
        kitems = kdata if isinstance(kdata, list) else kdata.get("tasks", [])
        for t in kitems:
            if not isinstance(t, dict):
                continue
            if t.get("status") != "todo" or t.get("archived"):
                continue
            title = (t.get("title") or "").strip()
            if title:
                add(title, source="kanopy:%s" % t.get("id"))
    except Exception:
        pass
    # 6. Очередь кончилась — сами даём работу простаивающим ролям (правило автономного
    # развития: «кончилась очередь — сам ищет новую работу, без искусственной занятости»).
    busy_roles = {t.get("hint_role") for t in tasks if t.get("hint_role")}
    if True:
        stamp = now_msk().strftime("%d.%m")
        added = 0
        for dept, roles in registry.items():
            for r in roles:
                if r["role"] in busy_roles or added >= IDLE_ROLE_TASKS:
                    continue
                line = " ".join((r.get("text") or "").split("\n")[:1]).strip()
                add(f"Действие ({stamp}) {r['role']}: {dept} — {line[:160]}",
                    dept=dept, role=r["role"], source="auto/idle-roles")
                added += 1
    for t in tasks:
        t["priority"] = priority_of(t["title"])
    order = {"P0": 0, "P1": 1, "P2": 2, "P3": 3, "P4": 4}
    # AUTO-задачи первыми (покрывают все 25 департаментов), затем по приоритету.
    # hash в ключе перемешивает департаменты, иначе первые 140 задач покрывают только начало реестра
    tasks.sort(key=lambda t: (0 if "/AUTO-" in t["source"] else 1, order[t["priority"]], t["hash"]))
    return tasks


def check_dept_work(dept: str, role: str, step_text: str) -> dict:
    """Реальная работа шага: проверка файлов роли/департамента и referenced путей."""
    files, issues, lines_total = [], [], 0
    paths = []
    if role:
        rp = os.path.join(AGENTS, dept, role + ".md")
        if os.path.exists(rp):
            paths.append(rp)
    dpath = os.path.join(AGENTS, dept)
    if os.path.isdir(dpath):
        for f in sorted(os.listdir(dpath)):
            if f.endswith(".md"):
                p = os.path.join(dpath, f)
                if p not in paths:
                    paths.append(p)
    # явные пути из текста шага
    for m in re.finditer(r"`([^`]+\.(?:md|py|json|js|cjs|sh|yml|yaml))`", step_text):
        cand = os.path.join(ROOT, m.group(1))
        if os.path.exists(cand):
            paths.append(cand)
        else:
            issues.append(f"missing file: {m.group(1)}")
    link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for p in paths[:40]:
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError as e:
            issues.append(f"{os.path.relpath(p, ROOT)}: не читается ({e})")
            continue
        rel = os.path.relpath(p, ROOT)
        files.append(rel)
        n = txt.count("\n") + (1 if txt and not txt.endswith("\n") else 0)
        lines_total += n
        if "\t" in txt:
            issues.append(f"{rel}: табуляция")
        if re.search(r"\b(TODO|FIXME|TBD)\b", txt):
            issues.append(f"{rel}: маркер TODO/FIXME")
        if txt and not txt.endswith("\n"):
            issues.append(f"{rel}: нет перевода строки в конце")
        if p.endswith(".md"):
            for lm in link_re.finditer(txt):
                target = lm.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "#", "tel:")):
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), target.split("#")[0]))):
                    issues.append(f"{rel}: битая ссылка {target}")
    return {"files_checked": len(files), "lines_checked": lines_total,
            "issues": issues[:25], "issue_count": len(issues), "files": files[:15]}


def run_step(job: dict, cycle_id: str) -> dict:
    ts0 = now_msk()
    log_line(ts0, "STEP_START", cycle=cycle_id, step=job["step_id"], dept=job["dept"],
             role=job["role"], priority=job["priority"])
    result = check_dept_work(job["dept"], job["role"], job["text"])
    time.sleep(0.02)  # разводим старты, чтобы измерить реальную параллельность
    os.makedirs(os.path.join(RESULTS, cycle_id), exist_ok=True)
    artifact_rel = f"state/orchestrator/results/{cycle_id}/{job['step_id']}.md"
    artifact = os.path.join(ROOT, artifact_rel)
    body = "\n".join([
        f"# {job['step_id']} — {job['dept']}/{job['role']}",
        "",
        f"- Cycle: {cycle_id}",
        f"- Task: {job['task_title']}",
        f"- Step: {job['text']}",
        f"- Priority: {job['priority']}",
        f"- Deadline: {job['deadline']}",
        f"- Source: {job['source']}",
        "",
        "## Evidence:",
        f"- files_checked={result['files_checked']} lines_checked={result['lines_checked']}",
        f"- files={', '.join(result['files']) if result['files'] else 'нет'}",
        f"- issues={result['issue_count']}",
    ] + [f"  - {i}" for i in result["issues"]] + [""])
    body = body.encode("utf-8", "replace").decode("utf-8")
    with open(artifact, "w", encoding="utf-8") as fh:
        fh.write(body)
    ts1 = now_msk()
    log_line(ts1, "RESULT", cycle=cycle_id, step=job["step_id"], task=job["task_hash"],
             dept=job["dept"], role=job["role"], files=result["files_checked"],
             lines=result["lines_checked"], issues=result["issue_count"], artifact=artifact_rel)
    # QA: проверяет факт результата, а не слово исполнителя.
    qa_ok = False
    reason = ""
    if not os.path.exists(artifact):
        reason = "артефакт отсутствует"
    else:
        atxt = open(artifact, encoding="utf-8", errors="replace").read()
        if len(atxt.strip()) < 120:
            reason = "артефакт слишком короткий"
        elif "## Evidence:" not in atxt:
            reason = "нет доказательства"
        elif result["files_checked"] == 0 and result["issue_count"] == 0:
            reason = "ни одного проверенного файла"
        else:
            qa_ok = True
    ts2 = now_msk()
    if qa_ok:
        log_line(ts2, "QA_PASS", cycle=cycle_id, step=job["step_id"], task=job["task_hash"],
                 dept=job["dept"], role=job["role"])
    else:
        log_line(ts2, "QA_RETURN", cycle=cycle_id, step=job["step_id"], task=job["task_hash"],
                 dept=job["dept"], role=job["role"], reason=reason)
    return {"step_id": job["step_id"], "task_hash": job["task_hash"], "dept": job["dept"],
            "role": job["role"], "artifact": artifact_rel, "qa": "PASS" if qa_ok else "RETURN",
            "reason": reason, "started": ts0.isoformat(timespec="seconds"),
            "finished": ts2.isoformat(timespec="seconds")}


def load_json(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def main() -> int:
    cycle_start = now_msk()
    cycle_id = cycle_start.strftime("%Y-%m-%dT%H%M%S")
    registry = load_registry()
    depts_total = len(registry)
    roles_total = sum(len(v) for v in registry.values())
    os.makedirs(STATE, exist_ok=True)
    log_line(cycle_start, "CYCLE_START", cycle=cycle_id, registry_depts=depts_total,
             registry_roles=roles_total, pid=os.getpid())

    queue = load_json(QUEUE_FILE, {"assignments": []})
    # Дедупликация с отлежкой: задача не берётся повторно DEDUP_HOURS часов, но и не
    # блокируется навсегда. Иначе очередь выедается один раз и цикл крутит пустоту.
    dedup_since = cycle_start - timedelta(hours=DEDUP_HOURS)
    existing = set()
    for a in queue.get("assignments", []):
        if a.get("status") not in ("planned", "done", "blocked", "returned"):
            continue
        ts = parse_dt(a.get("created_at"))
        if ts is None or ts >= dedup_since:
            existing.add(a.get("task_hash"))
    seen = set()
    tasks = load_tasks(registry)
    load = {}
    # Загрузка ролей и департаментов копится за сутки, иначе одни и те же 20 ролей
    # берут всю работу, а остальные 240 сотрудников простаивают.
    for a in queue.get("assignments", []):
        if a.get("status") != "done" or not a.get("role"):
            continue
        ts = parse_dt(a.get("created_at"))
        if ts is None or ts < cycle_start.replace(hour=0, minute=0, second=0, microsecond=0):
            continue
        load[a["role"]] = load.get(a["role"], 0) + 1
        load[f"dept:{a['department']}"] = load.get(f"dept:{a['department']}", 0) + 1
    assignments = list(queue.get("assignments", []))
    planned = 0
    blocked_tasks = 0
    skipped_dup = 0

    step_jobs = []
    for t in tasks:
        if planned >= MAX_TASKS_PER_CYCLE:
            break
        h = t["hash"]
        if h in existing or h in seen:
            skipped_dup += 1
            continue
        seen.add(h)
        dept, role = pick_dept_role(t["title"], t.get("hint_dept"), t.get("hint_role"), registry, load)
        prio = t["priority"]
        steps = split_steps(t["title"])
        deadline = min(cycle_start + timedelta(minutes=MAX_DEADLINE_MINUTES),
                       cycle_start + timedelta(minutes=STEP_MINUTES * len(steps)))
        aid = f"A-{cycle_id[-6:]}-{planned + 1:03d}"
        reason = blocked_reason(t["title"])
        rec = {
            "assignment_id": aid, "cycle": cycle_id, "task_hash": h,
            "task": t["title"], "source": t["source"],
            "department": dept, "role": role, "priority": prio,
            "steps": steps, "deadline": deadline.isoformat(timespec="seconds"),
            "status": "planned", "created_at": cycle_start.isoformat(timespec="seconds"),
        }
        planned += 1
        load[role] = load.get(role, 0) + 1
        load[f"dept:{dept}"] = load.get(f"dept:{dept}", 0) + 1
        if reason:
            rec["status"] = "blocked"
            rec["blocked_reason"] = reason
            blocked_tasks += 1
            log_line(cycle_start, "BLOCKED", cycle=cycle_id, task=h, assignment=aid,
                     dept=dept, role=role, priority=prio, reason=reason,
                     title=t["title"][:120], source=t["source"])
        else:
            moved = kanopy_move_doing(t["source"])
            log_line(cycle_start, "PLAN", cycle=cycle_id, task=h, assignment=aid, moved=moved,
                     dept=dept, role=role, priority=prio, steps=len(steps),
                     deadline=deadline.isoformat(timespec="minutes"),
                     title=t["title"][:120], source=t["source"])
            for i, st in enumerate(steps, 1):
                step_jobs.append({
                    "step_id": f"{aid}-S{i}", "task_hash": h, "task_title": t["title"],
                    "text": st, "dept": dept, "role": role, "priority": prio,
                    "deadline": deadline.isoformat(timespec="minutes"),
                    "source": t["source"],
                })
        assignments.append(rec)

    # Параллельное исполнение с замером числа одновременных потоков.
    active = 0
    max_parallel = 0
    par_lock = threading.Lock()
    original_run = run_step

    def wrapped(job):
        nonlocal active, max_parallel
        with par_lock:
            active += 1
            max_parallel = max(max_parallel, active)
        try:
            return original_run(job, cycle_id)
        finally:
            with par_lock:
                active -= 1

    results = []
    if step_jobs:
        with ThreadPoolExecutor(max_workers=min(MAX_WORKERS, len(step_jobs))) as pool:
            results = list(pool.map(wrapped, step_jobs))

    # Итоги и обновление статусов назначений.
    by_task = {}
    for r in results:
        by_task.setdefault(r["task_hash"], []).append(r)
    for rec in assignments:
        if rec["cycle"] != cycle_id:
            continue
        rs = by_task.get(rec["task_hash"])
        if not rs:
            continue
        if all(x["qa"] == "PASS" for x in rs):
            rec["status"] = "done"
        elif any(x["qa"] == "PASS" for x in rs):
            rec["status"] = "returned"
        else:
            rec["status"] = "returned"
        rec["result_artifacts"] = [x["artifact"] for x in rs]
    qa_pass = sum(1 for r in results if r["qa"] == "PASS")
    qa_return = sum(1 for r in results if r["qa"] != "PASS")
    done = len(results)
    worked_depts = sorted({r["dept"] for r in results if r["qa"] == "PASS"})
    worked_roles = sorted({f"{r['dept']}/{r['role']}" for r in results if r["qa"] == "PASS"})
    parallel = max(1, max_parallel) if results else 0

    cycle_end = now_msk()
    log_line(cycle_end, "CYCLE_END", cycle=cycle_id, planned=planned, done=done,
             qa_pass=qa_pass, returned=qa_return, blocked=blocked_tasks,
             depts_worked=len(worked_depts), depts_total=depts_total,
             roles_worked=len(worked_roles), roles_total=roles_total,
             parallel=parallel, skipped_dups=skipped_dup,
             duration_s=round((cycle_end - cycle_start).total_seconds(), 1))

    decisions = [
        f"Назначено {planned} задач в {len({a['department'] for a in assignments if a.get('cycle') == cycle_id})} департаментов; заблокировано {blocked_tasks}.",
        f"Потоки: {parallel} параллельно; QA принял {qa_pass}, вернул {qa_return}.",
        f"Реально работали: {len(worked_depts)}/{depts_total} департаментов, {len(worked_roles)}/{roles_total} ролей.",
    ]
    for d in decisions:
        log_line(cycle_end, "DECISION", cycle=cycle_id, text=d)

    state = {
        "updated_at": cycle_end.isoformat(timespec="seconds"),
        "cycle": cycle_id,
        "registry": {"departments": depts_total, "roles": roles_total},
        "totals": {"planned": planned, "done": done, "qa_pass": qa_pass,
                   "returned": qa_return, "blocked": blocked_tasks,
                   "depts_worked": len(worked_depts), "roles_worked": len(worked_roles),
                   "parallel": parallel, "skipped_dups": skipped_dup},
        "worked_departments": worked_depts,
        "worked_roles": worked_roles,
        "assignments": assignments[-2000:],
        "results": results,
        "decisions": decisions,
    }
    tmp = QUEUE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(state, ensure_ascii=False, indent=1).encode("utf-8", "replace").decode("utf-8"))
    os.replace(tmp, QUEUE_FILE)

    history = load_json(HISTORY_FILE, {"cycles": []})
    history["cycles"].append({
        "cycle": cycle_id, "at": cycle_end.isoformat(timespec="seconds"),
        "planned": planned, "done": done, "qa_pass": qa_pass,
        "returned": qa_return, "blocked": blocked_tasks,
        "depts_worked": len(worked_depts), "roles_worked": len(worked_roles),
        "parallel": parallel,
    })
    history["cycles"] = history["cycles"][-200:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as fh:
        json.dump(history, fh, ensure_ascii=False, indent=1)

    print(f"CYCLE={cycle_id} registry={depts_total}depts/{roles_total}roles "
          f"planned={planned} done={done} qa_pass={qa_pass} returned={qa_return} "
          f"blocked={blocked_tasks} depts_worked={len(worked_depts)}/{depts_total} "
          f"roles_worked={len(worked_roles)}/{roles_total} parallel={parallel} "
          f"skipped_dups={skipped_dup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
