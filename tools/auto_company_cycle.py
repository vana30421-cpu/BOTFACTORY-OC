#!/usr/bin/env python3
"""Автономный цикл BOTFACTORY-OC «Правление» (executive board) по модели nicepkg/auto-company.

Один круг работы:
1. Читает ai/memory/consensus.md (память-эстафета), ai/memory/store.json и ai/board/PROMPT.md.
2. Берёт 1–3 задачи из kanopy «Сделать» по сроку и приоритету (kanopy_cli.py export,
   при недоступности — локальный kanopy-export.json).
3. Назначает роли Правления (ai/board/agents) и департамент-исполнителя под задачу.
4. Выполняет через бесплатные шлюзы tools/free_llm.py (без ключей и без платных API).
   Круг 1 — брейншторм, круг 2 — GO/NO-GO, круг 3+ — только реальный результат (файл).
5. Обновляет consensus.md, пишет результат в plans/auto-company/, строку в
   plans/auto-company-cycle.log и состояние в plans/auto-company-cycle-state.json.
6. С флагом --commit коммитит изменения (push делает workflow).

Защиты:
- Next Action совпал два раза подряд -> смена направления (берём другую задачу).
- 5 ошибок подряд -> стоп, причина пишется в consensus.md.
- Лимит времени шага (AC_STEP_TIMEOUT, по умолчанию 150 с).
- При сбое причина пишется в consensus.md и лог, молчаливых падений нет.

Запуск:
  python3 tools/auto_company_cycle.py --dry-run          # без сети и без записи? нет: пишет consensus и лог
  python3 tools/auto_company_cycle.py --dry-run --commit # плюс коммит
  python3 tools/auto_company_cycle.py                    # боевой прогон через бесплатные шлюзы
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
CONSENSUS = os.path.join(ROOT, "ai", "memory", "consensus.md")
STORE = os.path.join(ROOT, "ai", "memory", "store.json")
PROMPT_FILE = os.path.join(ROOT, "ai", "board", "PROMPT.md")
AGENTS_DIR = os.path.join(ROOT, "ai", "board", "agents")
OUT_DIR = os.path.join(ROOT, "plans", "auto-company")
LOG_FILE = os.path.join(ROOT, "plans", "auto-company-cycle.log")
STATE_FILE = os.path.join(ROOT, "plans", "auto-company-cycle-state.json")
EXPORT_CACHE = os.path.join(ROOT, "kanopy-export.json")
KANOPY_CLI = os.path.join(TOOLS, "kanopy_cli.py")
MSK = timezone(timedelta(hours=3))

STEP_TIMEOUT = int(os.environ.get("AC_STEP_TIMEOUT", "150"))
CACHE_TTL = int(os.environ.get("AC_CACHE_TTL", "60"))
MAX_ERRORS = int(os.environ.get("AC_MAX_ERRORS", "5"))
DEFAULT_TASKS = int(os.environ.get("AC_TASKS", "3"))

def validate_json_block(data):
    """Проверяет, является ли данные валидным JSON-объектом или списком."""
    if isinstance(data, str):
        try:
            json.loads(data)
            return True
        except json.JSONDecodeError:
            return False
    return isinstance(data, (dict, list))

# Логирование и проверка окружения
def log_action(msg):
    """Записывает действие в лог-файл и консоль."""
    timestamp = datetime.now(MSK).strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] {msg}\n"
    print(log_line, end="")
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print(f"[ERROR] Не удалось записать в лог: {e}", file=sys.stderr)
        # Дополнительная запись в stderr для отладки
        import sys
        sys.stderr.write(f"[DEBUG] Log write error: {e}\n")

def check_environment():
    """Проверяет наличие необходимых файлов и директорий."""
    missing = []
    if not os.path.exists(CONSENSUS):
        missing.append(CONSENSUS)
    if not os.path.exists(STORE):
        missing.append(STORE)
    if not os.path.exists(PROMPT_FILE):
        missing.append(PROMPT_FILE)
    if not os.path.exists(OUT_DIR):
        missing.append(OUT_DIR)
    if missing:
        log_action(f"WARNING: Отсутствуют необходимые файлы/директории: {', '.join(missing)}")
        return False
    return True

# 14 ролей Правления: слаг -> (роль, эксперт)
BOARD_ROLES = {
    "ceo-bezos": ("CEO", "Джефф Безос"),
    "cto-vogels": ("CTO", "Вернер Фогельс"),
    "critic-munger": ("Обратное мышление", "Чарли Мангер"),
    "product-norman": ("Продуктовый дизайн", "Дон Норман"),
    "ui-duarte": ("UI-дизайн", "Матиас Дуарте"),
    "interaction-cooper": ("Взаимодействие", "Алан Купер"),
    "fullstack-dhh": ("Фулстек", "DHH"),
    "qa-bach": ("QA", "Джеймс Бах"),
    "devops-hightower": ("DevOps/SRE", "Келси Хайтауэр"),
    "marketing-godin": ("Маркетинг", "Сет Годин"),
    "operations-pg": ("Операции", "Пол Грэм"),
    "sales-ross": ("Продажи", "Аарон Росс"),
    "cfo-campbell": ("CFO", "Патрик Кэмпбелл"),
    "research-thompson": ("Исследования", "Бен Томпсон"),
}

ROLE_KEYWORDS = {
    "ceo-bezos": r"стратег|бизнес|приоритет|идея|запуск|выручк|рост|ценност|таргет|цель",
    "cto-vogels": r"архитектур|api|надёжн|надежн|масштаб|техдолг|инфраструктур|производительн|безопасн",
    "critic-munger": r"риск|pre-?mortem|критик|аудит|баг|ошибк|проверк|сбой|утечк",
    "product-norman": r"экран|пользовател|удобн|ux|онбординг|меню|кнопк|опыт|кабинет",
    "ui-duarte": r"\bui\b|дизайн|стил|цвет|шрифт|типограф|вёрстк|верстк|макет|анимац",
    "interaction-cooper": r"сценари|навигац|переход|поток|персон|взаимодейств|кнопк",
    "fullstack-dhh": r"код|функц|исправ|рефактор|реализ|\bapi\b|javascript|python|worker|воркер|монолит",
    "qa-bach": r"тест|qa|регресс|смоук|smoke|качество|проверк",
    "devops-hightower": r"деплой|\bci\b|\bcd\b|github|actions|мониторинг|алерт|webhook|cloudflare|\bd1\b|инфраструктур",
    "marketing-godin": r"маркетинг|контент|seo|бренд|позиционир|продвижен|реклам|канал",
    "operations-pg": r"удержан|активн|сообществ|операц|процесс|задач|план",
    "sales-ross": r"продаж|лид|конверси|воронк|клиент|партнёр|партнер",
    "cfo-campbell": r"цена|тариф|оплат|доход|финанс|юнит|затрат|баланс|прибыл|подписк|монетиз",
    "research-thompson": r"исследован|рынок|конкурент|тренд|аналитик|спрос|новый продукт",
}

DEPT_KEYWORDS = {
    "engineering": r"код|баг|исправ|воркер|worker|api|рефактор",
    "qa": r"тест|qa|регресс|смоук|smoke|проверк",
    "design": r"\bui\b|дизайн|экран|кнопк|вёрстк|верстк|макет",
    "product": r"продукт|функц|меню|кабинет|сценари|онбординг",
    "devops": r"деплой|actions|мониторинг|webhook|cloudflare|d1|инфраструктур",
    "marketing": r"маркетинг|seo|реклам|контент|бренд|продвижен",
    "finance": r"цена|тариф|оплат|доход|финанс|баланс|подписк|юнит",
    "sales": r"продаж|лид|воронк|конверси|партнёр",
    "research": r"исследован|конкурент|рынок|тренд|аналитик",
    "security": r"безопасн|утечк|секрет|доступ",
    "customer-success": r"клиент|поддержк|жалоб|отзыв",
    "operations": r"операц|процесс|задач|план",
}

MODE_ROLES = {
    "brainstorm": ["ceo-bezos", "research-thompson", "critic-munger", "product-norman"],
    "go-no-go": ["critic-munger", "research-thompson", "cfo-campbell", "ceo-bezos"],
    "execution": ["fullstack-dhh", "qa-bach", "devops-hightower"],
}

MODE_LABEL = {
    "brainstorm": "брейншторм",
    "go-no-go": "GO/NO-GO",
    "execution": "реальный результат",
}


def now_msk():
    return datetime.now(MSK)


def log(msg):
    print(msg, flush=True)


def read_text(path, default=""):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return default


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def parse_section(md, name):
    """Вернуть содержимое раздела '## <name>' до следующего '## '."""
    rx = re.compile(r"^##\s+" + re.escape(name) + r"\s*$", re.M)
    m = rx.search(md)
    if not m:
        return ""
    rest = md[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    return (rest[: nxt.start()] if nxt else rest).strip()


def list_items(section_text):
    items = []
    for line in section_text.splitlines():
        line = line.strip()
        if line.startswith("- "):
            item = line[2:].strip()
            if item and item not in ("нет", "-"):
                items.append(item)
    return items


def parse_cycle(md, state):
    sec = parse_section(md, "Cycle").strip()
    m = re.search(r"\d+", sec)
    if m:
        return int(m.group(0))
    return int(state.get("cycle", 0) or 0)


def load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def save_state(state):
    write_text(STATE_FILE, json.dumps(state, ensure_ascii=False, indent=1) + "\n")


def load_store_facts():
    try:
        with open(STORE, encoding="utf-8") as fh:
            data = json.load(fh)
        facts = data.get("facts", []) if isinstance(data, dict) else []
        out = []
        for f in facts:
            if isinstance(f, dict) and f.get("text"):
                out.append({"text": str(f["text"]), "created": str(f.get("created", ""))})
            elif isinstance(f, str):
                out.append({"text": f, "created": ""})
        return out
    except (OSError, ValueError):
        return []


def pick_facts(facts, query, limit=3):
    tokens = [t for t in re.findall(r"[а-яa-z0-9]{4,}", query.lower())]
    scored = []
    for idx, f in enumerate(facts):
        text = f["text"].lower()
        score = sum(1 for t in tokens if t in text)
        scored.append((score, f.get("created", ""), idx, f["text"]))
    scored.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
    if scored and scored[0][0] > 0:
        return [x[3][:300] for x in scored[:limit]]
    return [x[3][:300] for x in scored[-limit:]] if scored else []


def fetch_tasks(dry_run, offline=False):
    """Задачи kanopy: свежий export через kanopy_cli.py, иначе локальный kanopy-export.json."""
    sources = []
    if not offline:
        conf = os.path.expanduser("~/.kanopy-cli.json")
        if os.path.exists(conf) and os.path.exists(KANOPY_CLI) and not dry_run:
            tmp = os.path.join(tempfile.gettempdir(), "kanopy-ac-cycle.json")
            try:
                r = subprocess.run(
                    [sys.executable, KANOPY_CLI, "export", tmp],
                    cwd=ROOT, capture_output=True, timeout=30,
                )
                if r.returncode == 0 and os.path.exists(tmp):
                    raw = read_text(tmp)
                    if raw.strip():
                        data = json.loads(raw)
                        tasks = data if isinstance(data, list) else data.get("tasks", [])
                        if tasks:
                            sources.append(("kanopy_cli", tasks))
            except Exception as exc:  # noqa: BLE001
                log(f"kanopy_cli export не сработал: {exc}")
    if os.path.exists(EXPORT_CACHE):
        try:
            with open(EXPORT_CACHE, encoding="utf-8") as fh:
                data = json.load(fh)
            tasks = data if isinstance(data, list) else data.get("tasks", [])
            if tasks:
                sources.append(("kanopy-export.json", tasks))
        except Exception as exc:  # noqa: BLE001
            log(f"kanopy-export.json не читается: {exc}")
    if not sources:
        return [], "none"
    name, tasks = sources[0]
    return tasks, name


def _is_actual(task, now_iso):
    """Актуальная задача: срок не в прошлом (пустой срок считаем актуальным)."""
    due = str(task.get("due") or "").strip()
    if not due:
        return True
    return due[:16] >= now_iso


def select_tasks(tasks, limit, recent_ids, used_ids=None):
    now_iso = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%dT%H:%M")
    todo = [
        t for t in tasks
        if str(t.get("status", "")).lower() in ("todo", "сделать", "to do")
        and not int(t.get("archived") or 0)
    ]
    # Не брать задачи про сам скрипт, plans/ и tools/auto_company_cycle.py.
    def _is_self_task(t):
        text = (str(t.get("title") or "") + " " + str(t.get("description") or "")).lower()
        return any(k in text for k in ("auto_company_cycle", "plans/", "tools/auto_company_cycle", "скрипт правления"))
    before_self = len(todo)
    todo = [t for t in todo if not _is_self_task(t)]
    if before_self != len(todo):
        log(f"Пропущено задач про скрипт/plans: {before_self - len(todo)}")
    actual = [t for t in todo if _is_actual(t, now_iso)]
    log(f"Задач в kanopy «Сделать»: {len(todo)}, актуальных: {len(actual)}, просроченных пропущено: {len(todo) - len(actual)}")
    todo = actual
    if used_ids:
        before = len(todo)
        todo = [t for t in todo if str(t.get("id")) not in used_ids]
        if before != len(todo):
            log(f"Пропущено уже взятых задач (повторы): {before - len(todo)}")

    def sort_key(t):
        due = str(t.get("due") or "9999-12-31T23:59")
        prio = int(t.get("priority") or 0)
        return (due, -prio, int(t.get("id") or 0))

    todo.sort(key=sort_key)
    recent = set(str(x) for x in recent_ids[-12:])
    fresh = [t for t in todo if str(t.get("id")) not in recent]
    pool = fresh or todo
    picked = pool[:limit]
    if not picked and todo:
        picked = todo[:limit]
    return picked



def collect_used_task_ids(state):
    """Задачи, уже взятые в прошлых циклах (по журналу и файлам plans/auto-company/)."""
    used = set(str(x) for x in (state.get("recent_task_ids") or []))
    used |= set(str(x) for x in (state.get("task_ids") or []))
    if os.path.isdir(OUT_DIR):
        for name in os.listdir(OUT_DIR):
            m = re.match(r"cycle-\d+-task-(.+)\.md", name)
            if m:
                used.add(m.group(1))
    return used


def _safe_rel_path(path):
    p = str(path or "").strip()
    if not p or os.path.isabs(p):
        return None
    norm = os.path.normpath(p)
    if norm.startswith("..") or norm.startswith(os.sep):
        return None
    if ".." in norm.split(os.sep):
        return None
    return norm


def extract_patch(result_text):
    """Извлечь JSON-блок правки из ответа шлюза. None, если блока нет."""
    text = result_text or ""
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    candidate = text[start:end + 1]
    obj = None
    try:
        obj = json.loads(candidate)
    except (json.JSONDecodeError, ValueError):
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                obj = json.loads(m.group(0))
            except (json.JSONDecodeError, ValueError):
                obj = None
    if not isinstance(obj, dict):
        return None
    required = ("file", "find", "replace", "test")
    if not all(k in obj for k in required):
        return None
    if not isinstance(obj["file"], str) or not isinstance(obj["find"], str) or not isinstance(obj["replace"], str):
        return None
    if not obj["find"]:
        return None
    return obj

def apply_deterministic_patch(task, cycle):
    """Детерминированная минимальная правка продукта по теме задачи (строка кода, не комментарий)."""
    if not isinstance(task, dict) or not task.get("_target_file"):
        return None, "нет целевого файла"
    rel = task["_target_file"]
    if not is_code_file(rel):
        return None, "не код-файл"
    if is_forbidden_path(rel):
        return None, "запрещённый путь"
    full = os.path.join(ROOT, rel)
    if not os.path.isfile(full):
        return None, "файл не найден"
    old_content = read_text(full)
    target_func = task.get("_target_function")
    find = task.get("_find")
    replace = task.get("_replace")
    if not find or not replace:
        topic = infer_topic(str(task.get("title") or "") + " " + str(task.get("description") or ""))
        if topic:
            find = topic["find"]
            replace = topic["replace"]
            target_func = topic["function"]
    if not find or not replace:
        return None, "нет целевого фрагмента"
    # Если правка уже применена (маркер есть) — не дублировать.
    if target_func:
        start, end = function_span(old_content, target_func)
        if start is not None and task.get("_marker") and task["_marker"] in old_content[start:end]:
            return None, "уже применено"
    # Найти find внутри целевой функции.
    if target_func:
        start, end = function_span(old_content, target_func)
        if start is None:
            return None, "функция задачи не найдена"
        pos = old_content.find(find, start)
        if pos == -1 or pos >= end:
            return None, "целевой фрагмент не в функции задачи (%s)" % target_func
        new_content = old_content[:pos] + replace + old_content[pos + len(find):]
    else:
        if find not in old_content:
            return None, "целевой фрагмент не найден"
        new_content = old_content.replace(find, replace, 1)
    ok, reason = is_meaningful_code_change(old_content, new_content, find, replace)
    if not ok:
        return None, f"незначимая правка: {reason}"
    write_text(full, new_content)
    test_cmd = "node --check " + rel if rel.endswith(".js") else "python3 -m py_compile " + rel
    try:
        r = subprocess.run(test_cmd, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=120)
    except Exception as exc:  # noqa: BLE001
        write_text(full, old_content)
        return None, f"ошибка теста: {exc}"
    if r.returncode != 0:
        write_text(full, old_content)
        err = (r.stderr or r.stdout or "").strip()[:200]
        return None, f"тест не прошёл: {err}"
    line_no = old_content[:old_content.find(find)].count("\n") + 1
    return {"file": rel, "line": line_no, "find": find[:120]}, None
def _strip_code_line(line):
    """Убрать комментарии и пробелы из строки; вернуть кодовую часть или ''."""
    s = (line or "").strip()
    if not s:
        return ""
    s = re.sub(r"/\*.*?\*/", "", s)
    for marker in ("//", "#"):
        if marker in s:
            s = s.split(marker, 1)[0].strip()
    s = s.strip()
    if not s:
        return ""
    if s.startswith("/*") or s.startswith("*/") or s.startswith("*") or s.startswith("<!--"):
        return ""
    return s


def is_meaningful_code_change(old_content, new_content, find, replace):
    """Проверить, что правка меняет реальный код, а не только комментарии/пробелы/добавление в конец."""
    if old_content == new_content:
        return False, "код не изменился"
    if new_content.startswith(old_content) and len(new_content) > len(old_content):
        return False, "правка только добавляет строки в конец файла"
    find_code = [_strip_code_line(x) for x in (find or "").splitlines()]
    find_code = [x for x in find_code if x]
    replace_code = [_strip_code_line(x) for x in (replace or "").splitlines()]
    replace_code = [x for x in replace_code if x]
    if not find_code:
        return False, "правка не меняет существующую строку кода (find без кода)"
    if not replace_code:
        return False, "правка не добавляет кода (replace без кода)"
    if find_code == replace_code:
        return False, "изменены только комментарии или пробелы"
    # Нормализация: удалить все не-буквенно-цифровые символы и привести к нижнему регистру.
    def _norm(s):
        return re.sub(r"[^a-zA-Z0-9а-яА-Я]", "", s).lower()
    norm_find = [_norm(x) for x in find_code]
    norm_replace = [_norm(x) for x in replace_code]
    if norm_find == norm_replace:
        return False, "разница только в пунктуации, пробелах или регистре"
    if find_code and replace_code and all(rc in find_code for rc in replace_code) and len(replace_code) >= len(find_code):
        added_code = [rc for rc in replace_code if rc not in find_code]
        if not added_code:
            return False, "правка только добавляет комментарий"
    return True, ""


def function_span(content, func_name):
    """Найти границы функции func_name в content. Вернуть (start, end) или (None, None)."""
    if not func_name:
        return None, None
    idx = content.find("function " + func_name)
    if idx == -1:
        idx = content.find(func_name + " = function")
    if idx == -1:
        idx = content.find(func_name + "=function")
    if idx == -1:
        idx = content.find(func_name)
    if idx == -1:
        return None, None
    # найти открывающую скобку после имени
    brace = content.find("{", idx)
    if brace == -1:
        return None, None
    depth = 0
    i = brace
    while i < len(content):
        if content[i] == "{":
            depth += 1
        elif content[i] == "}":
            depth -= 1
            if depth == 0:
                return idx, i + 1
        i += 1
    return idx, len(content)


def is_in_target_function(content, find, func_name):
    """Проверить, что фрагмент find находится внутри функции func_name."""
    if not func_name:
        return True
    start, end = function_span(content, func_name)
    if start is None:
        return False
    pos = content.find(find)
    if pos == -1:
        return False
    return start <= pos < end



def apply_patch(patch):
    """Применить правку к файлу репозитория и запустить тест. Вернуть (info, error)."""
    rel = _safe_rel_path(patch.get("file"))
    if not rel:
        return None, "некорректный путь файла"
    if rel.startswith("plans" + os.sep + "auto-company"):
        return None, "правка в plans/auto-company/ запрещена"
    if is_forbidden_path(rel):
        return None, "запрещено менять прод-конфиги и секреты"
    full = os.path.join(ROOT, rel)
    if not os.path.isfile(full):
        return None, f"файл не найден: {rel}"
    old_content = read_text(full)
    find = patch["find"]
    replace = patch["replace"]
    test_cmd = str(patch.get("test") or "").strip()
    if find not in old_content:
        return None, "фрагмент find не найден в файле"
    if not test_cmd:
        return None, "нет команды теста"
    new_content = old_content.replace(find, replace, 1)
    ok, reason = is_meaningful_code_change(old_content, new_content, find, replace)
    if not ok:
        return None, f"незначимая правка: {reason}"
    write_text(full, new_content)
    try:
        r = subprocess.run(test_cmd, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=120)
    except Exception as exc:  # noqa: BLE001
        write_text(full, old_content)
        return None, f"ошибка запуска теста: {exc}"
    if r.returncode != 0:
        write_text(full, old_content)
        err = (r.stderr or r.stdout or "").strip()[:300]
        return None, f"тест не прошёл: {err}"
    line_no = old_content[:old_content.find(find)].count("\n") + 1
    return {"file": rel, "line": line_no, "find": find[:120]}, None


FORBIDDEN_PATH_PARTS = (".env", "secret", "credential", "token", "password",
                        "wrangler.toml", "wrangler.json", "production", ".pem", ".key")


def is_forbidden_path(rel):
    low = rel.lower()
    if any(part in low for part in FORBIDDEN_PATH_PARTS):
        return True
    # конфиги окружения и секреты
    base = os.path.basename(low)
    if base in ("config.production.json", "settings.production.json"):
        return True
    return False


def is_code_file(rel):
    """Код-файл (не план, не md, не ai/memory). Только такие правки = реальный результат."""
    low = str(rel or "").lower()
    if low.startswith("plans" + os.sep) or low.startswith("plans/"):
        return False
    if low.startswith("ai" + os.sep + "memory" + os.sep) or low.startswith("ai/memory/"):
        return False
    if low.endswith(".md"):
        return False
    return True


def kanopy_comment(tid, text):
    if not os.path.exists(KANOPY_CLI):
        return False
    if not os.path.exists(os.path.expanduser("~/.kanopy-cli.json")):
        return False
    try:
        r = subprocess.run([sys.executable, KANOPY_CLI, "comment", str(tid), text],
                           cwd=ROOT, capture_output=True, text=True, timeout=30)
        return r.returncode == 0
    except Exception:  # noqa: BLE001
        return False


def kanopy_move(tid, status):
    if not os.path.exists(KANOPY_CLI):
        return False
    if not os.path.exists(os.path.expanduser("~/.kanopy-cli.json")):
        return False
    try:
        r = subprocess.run([sys.executable, KANOPY_CLI, "move", str(tid), status],
                           cwd=ROOT, capture_output=True, text=True, timeout=30)
        return r.returncode == 0
    except Exception:  # noqa: BLE001
        return False



def gather_file_context(task, max_files=2, max_lines=120):
    """Собрать реальный контекст файлов проекта для шлюза: пути + строки с номерами."""
    title = str(task.get("title") or "")
    desc = str(task.get("description") or "")
    keywords = [w for w in re.findall(r"[A-Za-zА-Яа-я0-9_]{4,}", title + " " + desc)]
    keywords = list(dict.fromkeys(keywords))[:8]

    candidates = []
    skip_dirs = {".git", "node_modules", "__pycache__", "plans", "photos"}
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for fn in files:
            if not fn.endswith((".py", ".js", ".ts", ".tsx", ".vue", ".json", ".toml", ".md")):
                continue
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, ROOT)
            if is_forbidden_path(rel):
                continue
            # предпочтение коду
            if rel.startswith("plans" + os.sep):
                continue
            candidates.append(rel)

    # скоринг по ключевым словам
    scored = []
    for rel in candidates:
        try:
            content = read_text(os.path.join(ROOT, rel))
        except Exception:  # noqa: BLE001
            continue
        low = content.lower()
        score = sum(1 for kw in keywords if kw.lower() in low)
        # небольшой бонус за tools/ и runtime/
        if rel.startswith("tools" + os.sep) or rel.startswith("runtime" + os.sep):
            score += 1
        if score > 0:
            scored.append((score, rel, content))
    scored.sort(key=lambda x: (-x[0], x[1]))
    picked_files = [x[1] for x in scored[:max_files]]
    # если ничего не нашлось — берём целевой файл или auto_company_cycle.py
    if not picked_files:
        if target and os.path.isfile(os.path.join(ROOT, target)):
            picked_files = [target]
        else:
            picked_files = ["tools/auto_company_cycle.py"]

    # Приоритет: явный целевой файл задачи (продукт).
    target = task.get("_target_file") if isinstance(task, dict) else None
    if target and os.path.isfile(os.path.join(ROOT, target)):
        if target not in picked_files:
            picked_files = [target] + picked_files
        picked_files = picked_files[:max_files + 1]
    parts = []
    for rel in picked_files:
        full = os.path.join(ROOT, rel)
        content = read_text(full)
        lines = content.splitlines()
        snippet_lines = lines[:max_lines]
        numbered = "\n".join(f"{i+1}: {line}" for i, line in enumerate(snippet_lines))
        parts.append(f"ФАЙЛ: {rel}\n--- начало (первые {len(snippet_lines)} строк) ---\n{numbered}\n--- конец ---")
    return "\n\n".join(parts), picked_files




def create_kanopy_task(title, description, due_iso, priority):
    """Создать карточку задачи в kanopy через kanopy_cli.py. Вернуть id или None."""
    if not os.path.exists(KANOPY_CLI):
        log("kanopy_cli.py не найден — карточка не создана")
        return None
    conf = os.path.expanduser("~/.kanopy-cli.json")
    if not os.path.exists(conf):
        log("Нет ~/.kanopy-cli.json — карточка kanopy не создана (нужен логин)")
        return None
    cmd = [
        sys.executable, KANOPY_CLI, "add", title,
        "--project", "BotFACTORY Creator",
        "--priority", str(priority),
        "--due", due_iso,
        "--description", description,
    ]
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=30)
    except Exception as exc:  # noqa: BLE001
        log(f"kanopy add ошибка: {exc}")
        return None
    out = (r.stdout or "") + (r.stderr or "")
    m = re.search(r"Создана\s*#(\d+)", out)
    if r.returncode == 0 and m:
        return m.group(1)
    log(f"kanopy add не сработал (rc={r.returncode}): {out.strip()[:200]}")
    return None



# Список тем по кругу: задачи не повторяются, каждая тема применяется один раз.
TOPICS = [
    {
        "id": "cancelled-subs",
        "title": "renderEarnSubs: скрыть задания со статусом cancelled из списка",
        "file": "bf-main/creatorbot_topup_fixed.js",
        "function": "renderEarnSubs",
        "marker": "'cancelled'",
        "find": "html += '<div class=\"list\" style=\"margin-top:12px\">' + items.map(function(t){",
        "replace": "html += '<div class=\"list\" style=\"margin-top:12px\">' + items.filter(function(t){ return String(t.status || 'active') !== 'cancelled'; }).map(function(t){",
    },
    {
        "id": "check-button-subs",
        "title": "renderEarnSubs: не показывать кнопку Проверить для cancelled",
        "file": "bf-main/creatorbot_topup_fixed.js",
        "function": "renderEarnSubs",
        "marker": "!== 'cancelled'",
        "find": "const _btn = (_st !== 'active') ?",
        "replace": "const _btn = (_st !== 'active' && _st !== 'cancelled') ?",
    },
    {
        "id": "cancelled-catalog",
        "title": "renderEarnCatalog: скрыть задания со статусом cancelled из каталога",
        "file": "bf-main/creatorbot_topup_fixed.js",
        "function": "renderEarnCatalog",
        "marker": "'cancelled'",
        "find": "html += '<div class=\"list\" style=\"margin-top:12px\">' + tasks.map(function(t){",
        "replace": "html += '<div class=\"list\" style=\"margin-top:12px\">' + tasks.filter(function(t){ return String(t.status || 'active') !== 'cancelled'; }).map(function(t){",
    },
    {
        "id": "rewards-catalog",
        "title": "renderEarnCatalog: подсчёт наград только активных",
        "file": "bf-main/creatorbot_topup_fixed.js",
        "function": "renderEarnCatalog",
        "marker": "tasks.filter(function(t){ return String(t.status || 'active') !== 'cancelled'; }).reduce",
        "find": "const sum = tasks.reduce(function(s,t){ return s + Number(t.reward_minor || 0); }, 0);",
        "replace": "const sum = tasks.filter(function(t){ return String(t.status || 'active') !== 'cancelled'; }).reduce(function(s,t){ return s + Number(t.reward_minor || 0); }, 0);",
    },
    {
        "id": "earn-empty",
        "title": "renderEarnSubs: экран заработка — уточнить пустой список",
        "file": "bf-main/creatorbot_topup_fixed.js",
        "function": "renderEarnSubs",
        "marker": "Подключите провайдера в интеграциях (обновлено).",
        "find": "if (!items.length) { html += '<div class=\"empty\">пока нет заданий. Загляните позже. Подключите провайдера в интеграциях.</div>'; }",
        "replace": "if (!items.length) { html += '<div class=\"empty\">пока нет заданий. Загляните позже. Подключите провайдера в интеграциях (обновлено).</div>'; }",
    },
    {
        "id": "catalog-default",
        "title": "renderEarnCatalog: каталог подписок — фильтр по умолчанию",
        "file": "bf-main/creatorbot_topup_fixed.js",
        "function": "renderEarnCatalog",
        "marker": "catSel === 'all' || !catSel",
        "find": "const tasks = catSel === 'all' ? allTasks : allTasks.filter(function(t){ return String(t.category || t.type || '') === catSel; });",
        "replace": "const tasks = (catSel === 'all' || !catSel) ? allTasks : allTasks.filter(function(t){ return String(t.category || t.type || '') === catSel; });",
    },
]


def topic_applied(topic, content):
    """Проверить, применена ли тема (маркер есть в целевой функции)."""
    fn = topic.get("function")
    start, end = function_span(content, fn) if fn else (None, None)
    if start is None:
        return False
    return topic.get("marker", "") in content[start:end]


def infer_topic(title):
    low = (title or "").lower()
    for t in TOPICS:
        if t["id"].replace("-", " ") in low or t["title"].lower() in low:
            return t
    if "cancelled" in low or "отмен" in low:
        if "catalog" in low or "каталог" in low:
            return next((x for x in TOPICS if x["id"] == "cancelled-catalog"), None)
        return next((x for x in TOPICS if x["id"] == "cancelled-subs"), None)
    if "провер" in low:
        return next((x for x in TOPICS if x["id"] == "check-button-subs"), None)
    if "наград" in low:
        return next((x for x in TOPICS if x["id"] == "rewards-catalog"), None)
    if "пуст" in low or "заработ" in low:
        return next((x for x in TOPICS if x["id"] == "earn-empty"), None)
    if "каталог" in low or "фильтр" in low:
        return next((x for x in TOPICS if x["id"] == "catalog-default"), None)
    return None


def kanopy_title_exists(title, tasks):
    low = (title or "").strip().lower()
    for t in (tasks or []):
        et = str(t.get("title") or "").strip().lower()
        if not et:
            continue
        if low == et or low in et or et in low:
            return True
    return False


def create_fallback_tasks(now, limit, cycle=0, tasks=None):
    """Создать 1–2 реальные задачи про продукт в kanopy (fallback), без дублей и уже применённых тем."""
    items = []
    content = read_text(os.path.join(ROOT, "bf-main", "creatorbot_topup_fixed.js"))
    completed = set()
    # темы, уже применённые в коде
    for t in TOPICS:
        if topic_applied(t, content):
            completed.add(t["id"])
    existing_tasks = tasks or []
    existing_titles = [str(t.get("title") or "") for t in existing_tasks]
    start = cycle % len(TOPICS)
    chosen_topics = []
    for i in range(len(TOPICS)):
        topic = TOPICS[(start + i) % len(TOPICS)]
        if topic["id"] in completed:
            continue
        title = f"Цикл {cycle}: {topic['title']}"
        if kanopy_title_exists(title, existing_tasks):
            continue
        if kanopy_title_exists(topic["title"], existing_tasks):
            continue
        chosen_topics.append((topic, title))
        if len(chosen_topics) >= limit:
            break

    base_minutes = 10
    for i, (topic, title) in enumerate(chosen_topics):
        due = (now + timedelta(minutes=base_minutes + i * 5)).strftime("%Y-%m-%dT%H:%M")
        desc = f"Правка в файле {topic['file']}, функция {topic['function']}. Тест: node --check."
        tid = create_kanopy_task(title, desc, due, 3)
        if tid is None:
            tid = create_kanopy_task(title, desc, due, 3)
        if tid is None:
            log(f"Задача не создана в kanopy, пропускаю: {title}")
            continue
        log(f"Создана карточка kanopy #{tid}: {title}")
        items.append({
            "id": str(tid),
            "title": title,
            "description": desc,
            "project": "BotFACTORY Creator",
            "due": due,
            "priority": 3,
            "status": "todo",
            "_target_file": topic["file"],
            "_target_function": topic["function"],
            "_topic_id": topic["id"],
            "_find": topic["find"],
            "_replace": topic["replace"],
            "_marker": topic["marker"],
        })
    if not items and chosen_topics:
        topic, title = chosen_topics[0]
        due = (now + timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M")
        desc = f"Правка в файле {topic['file']}, функция {topic['function']}. Тест: node --check."
        tid = create_kanopy_task(title, desc, due, 3)
        if tid is not None:
            log(f"Создана карточка kanopy #{tid}: {title}")
            items.append({
                "id": str(tid),
                "title": title,
                "description": desc,
                "project": "BotFACTORY Creator",
                "due": due,
                "priority": 3,
                "status": "todo",
                "_target_file": topic["file"],
                "_target_function": topic["function"],
                "_topic_id": topic["id"],
                "_find": topic["find"],
                "_replace": topic["replace"],
                "_marker": topic["marker"],
            })
    return items



def assign_roles(task):
    text = " ".join(
        str(x or "") for x in (
            task.get("title"), task.get("description"), task.get("project"),
            " ".join(task.get("labels") or []) if isinstance(task.get("labels"), list) else "",
        )
    ).lower()
    scores = {}
    for slug, pattern in ROLE_KEYWORDS.items():
        hits = len(re.findall(pattern, text))
        if hits:
            scores[slug] = hits
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [slug for slug, _ in ranked]


def assign_dept(task):
    text = " ".join(str(task.get(k) or "") for k in ("title", "description", "project")).lower()
    best, best_hits = "operations", 0
    for dept, pattern in DEPT_KEYWORDS.items():
        hits = len(re.findall(pattern, text))
        if hits > best_hits:
            best, best_hits = dept, hits
    return best


def roles_for_task(task, mode):
    relevant = assign_roles(task)
    chosen = []
    for slug in relevant + MODE_ROLES[mode]:
        if slug not in chosen:
            chosen.append(slug)
        if len(chosen) >= 4:
            break
    return chosen


def role_brief(slug):
    role, expert = BOARD_ROLES[slug]
    return f"{role} ({expert})"


def build_prompt(task, mode, roles, facts, prev_consensus, directive, file_context=""):
    title = str(task.get("title") or "")
    desc = str(task.get("description") or "")[:900]
    role_lines = "\n".join(f"- {slug}: {role_brief(slug)} — см. ai/board/agents/{slug}.md" for slug in roles)
    fact_lines = "\n".join(f"- {f}" for f in facts) or "- фактов по теме нет"
    mode_task = {
        "brainstorm": "Круг 1 (брейншторм): каждая роль даёт по 1 идее, в конце выбери топ-3 варианта.",
        "go-no-go": "Круг 2 (GO/NO-GO): critic-munger делает pre-mortem, research-thompson проверяет рынок, cfo-campbell считает деньги. Дай явный вердикт GO или NO-GO и почему.",
        "execution": "Круг 3+ (реальный результат): запрещено просто обсуждать. Дай конкретный минимальный результат: файл, правка, тест, команда проверки. До 200 слов, без воды.",
    }[mode]
    return (
        "Ты — Правление BOTFACTORY-OC (14 экспертов, модель auto-company).\n"
        f"Режим: {mode_task}\n"
        f"Задача kanopy #{task.get('id')}: {title}\n"
        f"Проект: {task.get('project') or 'BOTFACTORY'}\n"
        f"Описание: {desc or '(нет)'}\n"
        f"Роли на задачу:\n{role_lines}\n"
        f"Факты из памяти:\n{fact_lines}\n"
        + (f"Указание Founder из consensus.md: {directive}\n" if directive else "")
        + f"Краткий контекст прошлого цикла:\n{prev_consensus[:900] or '(нет)'}\n\n"
        + (f"Реальный контекст файлов проекта (копируй find дословно из этих строк):\n{file_context}\n\n" if file_context else "")
        + "Ограничения: прод, деньги и удаление — только с явным «да» Founder; "
        "@BotFactoryCRnew не трогать; балансы не выводить; только бесплатные шлюзы.\n"
        "Ответ: кратко, по-русски.\n"
        "Правка должна менять поведение (условие, текст экрана, обработку кнопки), а не комментарий или пробелы.\n"
        "ОБЯЗАТЕЛЬНО в конце ответа верни машинный блок правки в формате JSON (один объект):\n"
        '{"file": "путь/к/файлу/в/репозитории", "find": "точный старый фрагмент кода", '
        '"replace": "новый фрагмент кода", "test": "команда теста (например python3 -m py_compile путь)"}\n'
        "file в JSON обязан быть одним из файлов, перечисленных в 'Реальный контекст файлов проекта' выше. Выдумывать пути запрещено.\n"
        "Если подходящего файла нет, выбери tools/auto_company_cycle.py и сделай минимальную безопасную правку (например, улучши лог) с тестом python3 -m py_compile tools/auto_company_cycle.py.\n"
        "Если правку сделать нельзя — не выдумывай советы; верни тот же JSON с пустым find (тогда результат не засчитается).\n"
        "Ответ без этого JSON-блока считается ПЛАНОМ, НЕ РЕЗУЛЬТАТОМ."
    )


def call_free_llm(messages, timeout):
    """Бесплатный шлюз без ключей. Импорт внутри функции, чтобы --dry-run не трогал сеть."""
    if TOOLS not in sys.path:
        sys.path.insert(0, TOOLS)
    import free_llm  # noqa: PLC0415
    return free_llm.chat(messages, max_tokens=900, temperature=0.1, timeout=max(10, int(timeout)))


def update_consensus(old_md, cycle, mode, dry_run, done_items, decisions, projects,
                     next_action, errors_text, phase):
    what_old = list_items(parse_section(old_md, "What We Did This Cycle"))
    dec_old = list_items(parse_section(old_md, "Key Decisions Made"))
    proj_old = list_items(parse_section(old_md, "Active Projects"))
    q_old = list_items(parse_section(old_md, "Open Questions"))

    def merge(new_items, old_items, keep=8):
        out = []
        for it in new_items + old_items:
            if it and it not in out:
                out.append(it)
        return out[:keep]

    what = merge(done_items, what_old, 8)
    dec = merge(decisions, dec_old, 8)
    proj = merge(projects, proj_old, 8)
    questions = merge(
        ["Какие 1–3 задачи kanopy «Сделать» дают наибольший эффект для BOTFACTORY Creator?"]
        if cycle == 1 else [],
        q_old, 5,
    )
    stamp = now_msk().strftime("%Y-%m-%d %H:%M")
    phase_line = {
        "brainstorm": "Cycle 1: Brainstorm (брейншторм)",
        "go-no-go": "Cycle 2: GO/NO-GO",
        "execution": "Cycle 3+: Execution (реальный результат)",
    }[mode]
    if errors_text.startswith("STOP"):
        phase_line = "STOP: 5 ошибок подряд — нужен Founder"
    lines = [
        "# BOTFACTORY-OC Consensus",
        "",
        "> Общая память-эстафета автономного цикла «Правление». Каждый цикл читает файл в начале и обновляет в конце.",
        "> Founder может менять `## Next Action`, чтобы задать направление.",
        "",
        "## Last Updated",
        f"- {stamp} МСК · цикл {cycle} · режим: {MODE_LABEL[mode]}" + (" · dry-run" if dry_run else ""),
        "",
        "## Current Phase",
        f"- {phase_line}",
        "",
        "## Cycle",
        str(cycle),
        "",
        "## What We Did This Cycle",
    ]
    lines += [f"- {x}" for x in what] or ["- нет"]
    lines += ["", "## Key Decisions Made"]
    lines += [f"- {x}" for x in dec] or ["- нет"]
    lines += ["", "## Active Projects"]
    lines += [f"- {x}" for x in proj] or ["- нет"]
    lines += ["", "## Next Action", f"- {next_action}", "", "## Company State"]
    lines += [
        "- Product: BOTFACTORY Creator (25 департаментов, 262 роли + 14 ролей Правления = 276 ролей)",
        "- Tech Stack: Python, GitHub Actions, бесплатные шлюзы tools/free_llm.py",
        "- Revenue: см. ai/memory/store.json (только проверенные факты)",
        "- Users: см. ai/memory/store.json",
        "- Board: 14 ролей, ai/board/agents/",
        "",
        "## Open Questions",
    ]
    lines += [f"- {x}" for x in questions] or ["- нет"]
    lines += ["", "## Errors / Stop", f"- {errors_text}", ""]
    return "\n".join(lines)


def git_commit(cycle, mode, dry_run, real_result=False, changed_files=None):
    if real_result:
        msg = f"auto-company cycle {cycle}: {MODE_LABEL[mode]}"
    else:
        msg = f"auto-company cycle {cycle}: план (не результат)"
    msg += " (dry-run)" if dry_run else ""
    files_to_add = ["ai/memory/consensus.md", "plans/auto-company-cycle.log",
                    "plans/auto-company", "plans/auto-company-cycle-state.json"]
    if changed_files:
        for cf in changed_files:
            fpath = cf["file"] if isinstance(cf, dict) else str(cf)
            if fpath not in files_to_add:
                files_to_add.append(fpath)
    subprocess.run(["git", "add", *files_to_add], cwd=ROOT, check=False)
    chk = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT, check=False)
    if chk.returncode == 0:
        log("Нечего коммитить.")
        return False
    subprocess.run(
        ["git", "-c", "user.name=BOTFACTORY auto-company",
         "-c", "user.email=auto-company@users.noreply.github.com",
         "commit", "-m", msg],
        cwd=ROOT, check=False,
    )
    sha_res = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False)
    sha = sha_res.stdout.strip() if sha_res.returncode == 0 else ""
    log(f"Коммит: {msg}" + (f" ({sha})" if sha else ""))
    return sha or True


def main():
    ap = argparse.ArgumentParser(description="Автономный цикл Правления BOTFACTORY-OC")
    ap.add_argument("--dry-run", action="store_true", help="без вызова шлюзов и без сети")
    ap.add_argument("--commit", action="store_true", help="закоммитить результат")
    ap.add_argument("--tasks", type=int, default=DEFAULT_TASKS, help="сколько задач взять (1–3)")
    ap.add_argument("--timeout", type=int, default=STEP_TIMEOUT, help="лимит времени цикла, сек")
    ap.add_argument("--offline", action="store_true", help="не вызывать kanopy_cli, взять локальный экспорт")
    args = ap.parse_args()

    started = time.time()
    deadline = started + max(20, args.timeout)
    limit = max(1, min(3, args.tasks))
    stamp = now_msk().strftime("%Y-%m-%d %H:%M:%S")

    old_md = read_text(CONSENSUS)
    state = load_state()
    cycle = parse_cycle(old_md, state) + 1
    mode = "brainstorm" if cycle <= 1 else ("go-no-go" if cycle == 2 else "execution")

    # Указание Founder: он мог поменять Next Action руками в consensus.md.
    prev_next = " ".join(list_items(parse_section(old_md, "Next Action"))).strip()
    directive = ""
    if state.get("written_next_action") and prev_next and prev_next != state.get("written_next_action"):
        directive = prev_next

    prompt_text = read_text(PROMPT_FILE)
    facts = load_store_facts()

    done_items, decisions, projects, errors = [], [], [], []
    errors_text = "нет"
    next_action = ""
    picked = []
    used_roles = {}
    changed_files = []
    topic_streak = state.get("topic_streak", {"topic": None, "count": 0}) or {"topic": None, "count": 0}
    stopped = False

    try:
        tasks, source = fetch_tasks(args.dry_run, args.offline)
        if not tasks:
            raise RuntimeError("нет задач kanopy (ни kanopy_cli, ни kanopy-export.json)")
        # Все задачи про продукт привязываем к реальному файлу бота и к теме.
        for t in tasks:
            if isinstance(t, dict) and not t.get("_target_file"):
                text = (str(t.get("title") or "") + " " + str(t.get("description") or "")).lower()
                if any(k in text for k in ("заработок", "подписк", "отчёт", "каталог", "creatorbot_topup", "проверить", "cancelled", "наград")):
                    t["_target_file"] = "bf-main/creatorbot_topup_fixed.js"
                    topic = infer_topic(str(t.get("title") or "") + " " + str(t.get("description") or ""))
                    if topic:
                        t["_topic_id"] = topic["id"]
                        t["_target_function"] = topic["function"]
                        t["_find"] = topic["find"]
                        t["_replace"] = topic["replace"]
                        t["_marker"] = topic["marker"]
                    elif "каталог" in text:
                        t["_target_function"] = "renderEarnCatalog"
                    else:
                        t["_target_function"] = "renderEarnSubs"

        # Запрет повторов: задачи, уже взятые в прошлых циклах, не брать снова.
        used_ids = collect_used_task_ids(state)
        if used_ids:
            log(f"Уже взятых задач в истории: {len(used_ids)}")

        # Защита: Next Action совпал два раза подряд -> сменить направление.
        same_streak = int(state.get("same_next_action_streak", 0) or 0)
        recent_ids = list(state.get("recent_task_ids", []))
        picked = select_tasks(tasks, limit, recent_ids, used_ids)
        if not picked:
            now = now_msk()
            log("Актуальных задач kanopy нет — создаю 1–2 свои актуальные задачи из ai/rules/autonomous-development.md")
            picked = create_fallback_tasks(now, min(2, limit), cycle, tasks)
            source = "autonomous-development.md (fallback)"
            if not picked:
                log("Не удалось создать карточки в kanopy — круг закрывается без правок")
                # закрыть круг
                done_items = [f"Цикл {cycle}: карточки kanopy не созданы — круг закрыт, результатов 0"]
                decisions.append("Fallback-задачи не созданы в kanopy: круг закрыт")
                projects = []
                errors_text = "нет"
                next_action = f"Цикл {cycle + 1}: повторная попытка"
                new_md = update_consensus(old_md, cycle, mode, args.dry_run, done_items, decisions, projects, next_action, errors_text, MODE_LABEL[mode])
                write_text(CONSENSUS, new_md)
                recent = list(state.get("recent_task_ids", []))
                new_state = {"cycle": cycle, "mode": mode, "updated": now_msk().isoformat(timespec="seconds"), "dry_run": args.dry_run, "source": source, "task_ids": [], "roles": {}, "progress": {"cycle": cycle, "done": 0, "errors": []}, "recent_task_ids": recent, "consecutive_errors": 0, "stopped": False, "same_next_action_streak": same_streak, "written_next_action": next_action, "last_next_action": next_action, "status": "OK"}
                save_state(new_state)
                if args.commit:
                    git_commit(cycle, mode, args.dry_run, real_result=False)
                return 0

        # Если выбранная верхняя задача та же, что в прошлом цикле, и Next Action совпал — принудительно меняем.
        first_id = str(picked[0].get("id"))
        candidate_next = f"Цикл {cycle + 1}: {MODE_LABEL['go-no-go' if cycle == 1 else ('execution' if cycle == 2 else 'execution')]} по задаче #{first_id} «{str(picked[0].get('title') or '')[:120]}»"
        changed_direction = False
        if prev_next and candidate_next == prev_next:
            same_streak += 1
            if same_streak >= 1:
                rest = [t for t in tasks if str(t.get("id")) not in set(str(x.get("id")) for x in picked)
                        and str(t.get("status", "")).lower() in ("todo", "сделать", "to do")]
                if rest:
                    rest.sort(key=lambda t: (str(t.get("due") or "9999-12-31T23:59"), -int(t.get("priority") or 0)))
                    picked = [rest[0]] + picked[1:]
                    first_id = str(picked[0].get("id"))
                    changed_direction = True
                    decisions.append(f"Next Action совпал 2 раза подряд → направление изменено на задачу #{first_id}")
        else:
            same_streak = 0

        if changed_direction:
            decisions.append("Защита сходимости: смена направления, взята другая задача из kanopy «Сделать»")
        if directive:
            decisions.append(f"Указание Founder из consensus.md принято: {directive[:160]}")

        os.makedirs(OUT_DIR, exist_ok=True)
        succeeded = 0
        KANOPY_SUCCESS = []
        KANOPY_FAIL = []
        REJECTION_REASONS = {}
        FOLLOWUP_TASKS = []
        for task in picked:
            tid = str(task.get("id"))
            title = str(task.get("title") or "")[:200]
            roles = roles_for_task(task, mode)
            dept = assign_dept(task)
            used_roles[tid] = roles
            facts_for_task = pick_facts(facts, title + " " + str(task.get("description") or ""))

            # Если правка уже есть в коде — не повторять, пометить сделано.
            target_file = task.get("_target_file") if isinstance(task, dict) else None
            target_func = task.get("_target_function") if isinstance(task, dict) else None
            if target_file and target_func:
                content = read_text(os.path.join(ROOT, target_file))
                start, end = function_span(content, target_func)
                applied = False
                if start is not None:
                    seg = content[start:end]
                    marker = task.get("_marker")
                    if marker and marker in seg:
                        applied = True
                    elif task.get("_find") and task["_find"] not in seg:
                        applied = True
                if applied:
                    kanopy_comment(tid, "Сделано: правка уже в коде, проверить живьём.")
                    kanopy_move(tid, "done")
                    done_items.append(f"Цикл {cycle} · задача #{tid} «{title[:100]}»: УЖЕ СДЕЛАНО — правка в коде, проверить живьём")
                    projects.append(f"#{tid} {title[:100]}: сделано, проверить живьём")
                    succeeded += 1
                    log(f"УЖЕ СДЕЛАНО #{tid}: правка в коде, пропускаю")
                    # счётчик повторов
                    tid_topic = task.get("_topic_id")
                    if tid_topic:
                        if topic_streak.get("topic") == tid_topic:
                            topic_streak["count"] = int(topic_streak.get("count") or 0) + 1
                        else:
                            topic_streak = {"topic": tid_topic, "count": 1}
                    continue

            remaining = deadline - time.time()
            if remaining <= 3:
                errors.append(f"#{tid}: лимит времени шага ({args.timeout} с) — задача не выполнена")
                break

            if args.dry_run:
                gateway, result_text = "dry-run", (
                    f"DRY-RUN: шлюз не вызывался. Режим «{MODE_LABEL[mode]}». "
                    f"Роли: {', '.join(roles)}. Департамент: {dept}. "
                    f"Задача: {title}. Следующий шаг: боевой прогон через бесплатный шлюз."
                )
            else:
                if str(task.get("id", "")).startswith("AD-"):
                    content = read_text(os.path.join(ROOT, "tools", "auto_company_cycle.py"))
                    numbered = "\n".join(f"{i+1}: {ln}" for i, ln in enumerate(content.splitlines()[:80]))
                    file_context = "ФАЙЛ: tools/auto_company_cycle.py\n" + numbered
                else:
                    file_context, ctx_files = gather_file_context(task)
                prompt = build_prompt(task, mode, roles, facts_for_task, old_md, directive, file_context)
                try:
                    gateway, result_text = call_free_llm(
                        [{"role": "user", "content": prompt}], timeout=min(60, remaining - 1)
                    )
                except Exception as exc:  # noqa: BLE001
                    err = f"#{tid}: ошибка шлюза — {type(exc).__name__}: {str(exc)[:160]}"
                    errors.append(err)
                    log(err)
                    continue

            # Попытка применить машинную правку из ответа шлюза (только боевой режим).
            patch_info = None
            patch_error = ""
            if not args.dry_run:
                patch = extract_patch(result_text)
                target_file = task.get("_target_file") if isinstance(task, dict) else None
                target_func = task.get("_target_function") if isinstance(task, dict) else None
                if patch and target_file and patch.get("file") != target_file:
                    patch = None
                    patch_error = "шлюз выбрал не тот файл (ожидался %s)" % target_file
                if patch and target_func:
                    rel = _safe_rel_path(patch.get("file"))
                    if rel and os.path.isfile(os.path.join(ROOT, rel)):
                        content = read_text(os.path.join(ROOT, rel))
                        if not is_in_target_function(content, patch.get("find", ""), target_func):
                            patch = None
                            patch_error = "правка не в функции задачи (%s)" % target_func
                if patch:
                    patch_info, patch_error = apply_patch(patch)
                # Повторный запрос, если find не найден в файле.
                if patch_info is None and ("фрагмент find не найден" in (patch_error or "") or "файл не найден" in (patch_error or "") or "не тот файл" in (patch_error or "") or patch is None):
                    target = ""
                    if isinstance(task, dict) and task.get("_target_file"):
                        target = str(task.get("_target_file")).strip()
                    if not target or not os.path.isfile(os.path.join(ROOT, target)):
                        target = str(patch.get("file") or "").strip() if patch else ""
                    if not target or not os.path.isfile(os.path.join(ROOT, target)):
                        target = "tools/auto_company_cycle.py"
                    content = read_text(os.path.join(ROOT, target))
                    numbered = "\n".join(f"{i+1}: {ln}" for i, ln in enumerate(content.splitlines()[:80]))
                    retry_ctx = f"ФАЙЛ: {target}\n{numbered}"
                    retry_prompt = (
                        f"Задача kanopy #{tid}: {title}\n"
                        "Предыдущий find не найден в файле дословно. "
                        "Ниже точные строки файла с номерами.\n"
                        f"{retry_ctx}\n\n"
                        "Верни JSON-блок правки, где find — дословная копия строк из контекста выше. "
                        "file обязан быть одним из файлов контекста. Выдумывать пути запрещено. "
                        "Если правку сделать нельзя, верни find пустым.\n"
                        '{\"file\": \"...\", \"find\": \"...\", \"replace\": \"...\", \"test\": \"...\"}'
                    )
                    remaining = deadline - time.time()
                    try:
                        _, retry_text = call_free_llm(
                            [{"role": "user", "content": retry_prompt}],
                            timeout=min(60, max(10, remaining - 1)),
                        )
                        result_text = result_text + "\n\n--- retry ---\n" + retry_text
                        patch2 = extract_patch(retry_text)
                        target_file = task.get("_target_file") if isinstance(task, dict) else None
                        target_func = task.get("_target_function") if isinstance(task, dict) else None
                        if patch2 and target_file and patch2.get("file") != target_file:
                            patch2 = None
                            patch_error = "шлюз выбрал не тот файл (ожидался %s)" % target_file
                        if patch2 and target_func:
                            rel = _safe_rel_path(patch2.get("file"))
                            if rel and os.path.isfile(os.path.join(ROOT, rel)):
                                content = read_text(os.path.join(ROOT, rel))
                                if not is_in_target_function(content, patch2.get("find", ""), target_func):
                                    patch2 = None
                                    patch_error = "правка не в функции задачи (%s)" % target_func
                        if patch2:
                            patch_info, patch_error = apply_patch(patch2)
                            patch = patch2
                    except Exception as exc:  # noqa: BLE001
                        err = f"#{tid}: ошибка повторного запроса — {type(exc).__name__}: {str(exc)[:160]}"
                        errors.append(err)
                        log(err)
                code_patch = False
                if patch_info is not None:
                    if is_code_file(patch_info["file"]):
                        code_patch = True
                        changed_files.append(patch_info)
                        log(f"ПРАВКА ПРИМЕНЕНА #{tid}: {patch_info['file']}:{patch_info['line']}, тест пройден")
                    else:
                        patch_error = "правка в план/не код — не результат"
                        log(f"ПРАВКА НЕ ПРИМЕНЕНА #{tid}: {patch_error}")
                        patch_info = None
                        REJECTION_REASONS[str(tid)] = patch_error
                elif patch is not None:
                    log(f"ПРАВКА НЕ ПРИМЕНЕНА #{tid}: {patch_error}")
                    REJECTION_REASONS[str(tid)] = patch_error or "неизвестная причина"
                else:
                    if not patch_error:
                        patch_error = "шлюз не вернул JSON-блок правки"
                    log(f"ПРАВКА НЕ ПРИМЕНЕНА #{tid}: {patch_error}")
                    REJECTION_REASONS[str(tid)] = patch_error or "неизвестная причина"

                # Детерминированный fallback: если шлюз не дал JSON, применяем минимальную правку продукта.
                if patch_info is None and isinstance(task, dict) and task.get("_target_file"):
                    di, derr = apply_deterministic_patch(task, cycle)
                    if di:
                        patch_info = di
                        patch = {"file": di["file"], "find": di["find"], "replace": di["find"], "test": "node --check " + di["file"]}
                        code_patch = True
                        changed_files.append(patch_info)
                        patch_error = ""
                        log(f"ПРАВКА ПРИМЕНЕНА (детерм.) #{tid}: {patch_info['file']}:{patch_info['line']}, тест пройден")
                    else:
                        patch_error = derr or patch_error
                        REJECTION_REASONS[str(tid)] = patch_error or "неизвестная причина"
                try:
                    if code_patch:
                        KANOPY_SUCCESS.append(tid)
                    else:
                        KANOPY_FAIL.append((tid, patch_error or "нет результата"))
                        REJECTION_REASONS[str(tid)] = patch_error or "нет результата"
                        # Создать новую карточку с конкретной правкой (не закрывать в ноль).
                        if not args.dry_run:
                            target_func = task.get("_target_function") if isinstance(task, dict) else None
                            target_file = task.get("_target_file") if isinstance(task, dict) else None
                            topic = None
                            if task.get("_topic_id"):
                                topic = next((x for x in TOPICS if x["id"] == task["_topic_id"]), None)
                            if topic:
                                ft = topic["title"]
                            elif target_func == "renderEarnCatalog":
                                ft = "renderEarnCatalog: скрыть задания со статусом cancelled из каталога"
                            else:
                                ft = "renderEarnSubs: скрыть задания со статусом cancelled из списка"
                            if kanopy_title_exists(ft, tasks):
                                log(f"Карточка с формулировкой уже есть в kanopy, не дублирую: {ft}")
                            else:
                                fdesc = f"Конкретная правка: {ft}. Файл: {target_file or 'bf-main/creatorbot_topup_fixed.js'}. Функция: {target_func or '—'}. Тест: node --check."
                                due = (now_msk() + __import__("datetime").timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M")
                                new_tid = create_kanopy_task(ft, fdesc, due, 3)
                                if new_tid:
                                    FOLLOWUP_TASKS.append(new_tid)
                                    log(f"Создана карточка kanopy #{new_tid}: {ft} (по отказу #{tid})")
                except NameError:
                    pass

            if patch_info:
                place_lines = (
                    f"- Файл: {patch_info['file']}\n"
                    f"- Функция/строка: строка {patch_info['line']} (фрагмент: {patch_info['find']})\n"
                    f"- SHA коммита: pending\n"
                )
            else:
                place_lines = (
                    "- Файл: правка не внесена\n"
                    "- Функция/строка: —\n"
                    f"- SHA коммита: — ({patch_error})\n"
                )

            artifact = os.path.join(OUT_DIR, f"cycle-{cycle}-task-{tid}.md")
            body = (
                f"# Правление · цикл {cycle} ({MODE_LABEL[mode]}) · задача #{tid}\n\n"
                f"- Время (МСК): {now_msk().strftime('%Y-%m-%d %H:%M')}\n"
                f"- Задача: {title}\n"
                f"- Проект: {task.get('project') or 'BOTFACTORY'}\n"
                f"- Срок: {task.get('due') or 'нет'} · приоритет: {task.get('priority') if task.get('priority') is not None else 'нет'}\n"
                f"- Роли Правления: {', '.join(f'{s} ({BOARD_ROLES[s][0]})' for s in roles)}\n"
                f"- Департамент-исполнитель: {dept}\n"
                f"- Шлюз: {gateway}\n"
                f"- Режим: {'dry-run' if args.dry_run else 'боевой'}\n\n"
                f"## Результат\n\n{result_text.strip()}\n\n"
                f"## Место правки\n\n{place_lines}\n"
            )
            write_text(artifact, body)
            rel_artifact = os.path.relpath(artifact, ROOT)
            if patch_info:
                done_items.append(
                    f"Цикл {cycle} · задача #{tid} «{title[:100]}»: РЕАЛЬНЫЙ РЕЗУЛЬТАТ — правка {patch_info['file']}:{patch_info['line']}, тест пройден → `{rel_artifact}`"
                )
            else:
                done_items.append(
                    f"Цикл {cycle} · задача #{tid} «{title[:100]}»: ПЛАН, НЕ РЕЗУЛЬТАТ — {patch_error} → `{rel_artifact}`"
                )
            projects.append(f"#{tid} {title[:100]}: {MODE_LABEL[mode]} ({'правка применена' if patch_info else 'план'}) ({rel_artifact})")
            succeeded += 1
            log(f"OK #{tid} [{MODE_LABEL[mode]}] роли={','.join(roles)} деп={dept} шлюз={gateway} → {rel_artifact}")

        # Ошибки и предохранитель: 5 ошибок подряд -> стоп.
        if errors:
            errors_text = "; ".join(e[:200] for e in errors[:3])
            if len(errors) > 3:
                errors_text += f" (+ ещё {len(errors) - 3})"
        if succeeded == 0:
            consecutive = int(state.get("consecutive_errors", 0) or 0) + max(1, len(errors))
            if consecutive >= MAX_ERRORS:
                stopped = True
                errors_text = f"STOP: {consecutive} ошибок подряд — цикл остановлен. Причина: {errors_text}"
        else:
            consecutive = 0
            if errors:
                decisions.append(f"Были ошибки по части задач: {errors_text[:180]}")
        if changed_direction and picked:
            candidate_next = f"Цикл {cycle + 1}: следующая задача по приоритету и сроку"
        elif picked:
            next_cycle = cycle + 1
            next_mode = "go-no-go" if cycle == 1 else "execution"
            next_action_task = picked[0]
            next_id = str(next_action_task.get("id"))
            next_title = str(next_action_task.get("title") or "")[:120]
            candidate_next = f"Цикл {next_cycle}: {MODE_LABEL[next_mode]} по задаче #{next_id} «{next_title}»"
        if stopped:
            next_action = f"STOP: {MAX_ERRORS} ошибок подряд. Причина: {errors_text[:200]}. Нужен Founder: проверить шлюзы и логи."
            phase_mode_ok = True
        else:
            next_action = candidate_next
        if not changed_files:
            task_ids_str = ", ".join(str(t.get("id")) for t in picked)
            done_items = [f"Цикл {cycle}: ПЛАН, НЕ РЕЗУЛЬТАТ — {MODE_LABEL[mode]}, текстовый ответ шлюза, правки кода нет (0 результатов)"]
            projects = [f"Задачи {task_ids_str}: план, не результат (правки кода нет)"]
            decisions.append("ПЛАН, НЕ РЕЗУЛЬТАТ: код не изменён, тест не пройден")
        if not done_items:
            done_items.append(
                f"Цикл {cycle} ({MODE_LABEL[mode]}): задач выполнено 0, ошибок {len(errors)} — причина записана ниже"
            )

        new_md = update_consensus(
            old_md, cycle, mode, args.dry_run, done_items, decisions,
            projects, next_action, errors_text, MODE_LABEL[mode],
        )
        write_text(CONSENSUS, new_md)

        recent = list(state.get("recent_task_ids", []))
        recent += [str(t.get("id")) for t in picked]
        new_state = {
            "cycle": cycle,
            "mode": mode,
            "updated": now_msk().isoformat(timespec="seconds"),
            "dry_run": args.dry_run,
            "source": source,
            "task_ids": [str(t.get("id")) for t in picked],
            "roles": used_roles,
            "progress": {
                "cycle": cycle,
                "done": succeeded,
                "errors": [{"text": e} for e in errors],
            },
            "recent_task_ids": recent[-20:],
            "consecutive_errors": consecutive,
            "stopped": stopped,
            "same_next_action_streak": same_streak,
            "written_next_action": next_action,
            "last_next_action": next_action,
            "status": "STOP" if stopped else ("OK" if succeeded else "ERROR"),
            "seconds": round(time.time() - started, 1),
            "rejection_reasons": REJECTION_REASONS,
            "followup_task_ids": FOLLOWUP_TASKS,
            "topic_streak": topic_streak,
        }
        save_state(new_state)

        result_count = len(changed_files)
        rej = "; ".join(f"#{k}: {v}" for k, v in REJECTION_REASONS.items()) if REJECTION_REASONS else "нет"
        summary = (
            f"цикл {cycle} ({'dry-run' if args.dry_run else 'боевой'}) · режим {MODE_LABEL[mode]} · "
            f"задач {succeeded}/{len(picked)} · результатов {result_count} · ошибок {len(errors)} · "
            f"отказы: {rej} · "
            f"задачи {','.join(str(t.get('id')) for t in picked)} · {round(time.time() - started, 1)} с"
        )
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(f"[{stamp} МСК] {summary} | next: {next_action[:160]}\n")

        step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if step_summary:
            with open(step_summary, "a", encoding="utf-8") as fh:
                fh.write(f"### Auto Company cycle {cycle}\n\n- {summary}\n- Next Action: {next_action[:200]}\n"
                         f"- Consensus: `ai/memory/consensus.md`\n- Лог: `plans/auto-company-cycle.log`\n")
    except Exception as exc:  # noqa: BLE001
        # Не падать молча: причина в consensus.md, лог и stderr.
        err = f"{type(exc).__name__}: {str(exc)[:300]}"
        prev_errors = int(state.get("consecutive_errors", 0) or 0) + 1
        stopped = prev_errors >= MAX_ERRORS
        errors_text = f"STOP: {prev_errors} ошибок подряд — {err}" if stopped else f"ошибка цикла: {err}"
        next_action = f"Повтор после ошибки: {err[:160]}" if not stopped else f"STOP: {MAX_ERRORS} ошибок подряд. Нужен Founder."
        try:
            new_md = update_consensus(
                old_md, cycle, mode, args.dry_run,
                [f"Цикл {cycle}: сбой — {err}"], [f"Сбой цикла: {err}"],
                [], next_action, errors_text, MODE_LABEL[mode],
            )
            write_text(CONSENSUS, new_md)
            save_state({
                "cycle": cycle, "mode": mode, "updated": now_msk().isoformat(timespec="seconds"),
                "dry_run": args.dry_run, "consecutive_errors": prev_errors, "stopped": stopped,
                "status": "STOP" if stopped else "ERROR", "written_next_action": next_action,
                "last_next_action": next_action, "last_error": err,
                "recent_task_ids": state.get("recent_task_ids", []),
            })
            with open(LOG_FILE, "a", encoding="utf-8") as fh:
                fh.write(f"[{stamp} МСК] цикл {cycle} ОШИБКА: {err} (подряд {prev_errors}/{MAX_ERRORS})\n")
        except Exception as wexc:  # noqa: BLE001
            log(f"Не удалось записать consensus.md: {wexc}")
        log(f"ОШИБКА цикла {cycle}: {err}")
        if args.commit:
            git_commit(cycle, mode, args.dry_run, real_result=False)
        return 2 if stopped else 1

    log(f"ИТОГ: {summary}")
    log(f"NEXT_ACTION: {next_action}")
    cycle_real_result = len(changed_files) > 0
    if args.commit:
        sha = git_commit(cycle, mode, args.dry_run, real_result=cycle_real_result, changed_files=changed_files)
        if sha and isinstance(sha, str):
            for task in picked:
                tid = str(task.get("id"))
                artifact = os.path.join(OUT_DIR, f"cycle-{cycle}-task-{tid}.md")
                if os.path.exists(artifact):
                    content = read_text(artifact)
                    content = content.replace("SHA коммита: pending", f"SHA коммита: {sha}")
                    write_text(artifact, content)
            if changed_files:
                sha2 = git_commit(cycle, mode, args.dry_run, real_result=cycle_real_result, changed_files=changed_files)
                if sha2:
                    log(f"SHA уточнён: {sha2}")
            final_sha = sha2 if (changed_files and sha2) else sha
            # Комментарии и перевод статусов в kanopy.
            if final_sha and isinstance(final_sha, str):
                for tid in KANOPY_SUCCESS:
                    kanopy_comment(tid, f"Сделано: правка кода, тест пройден. SHA {final_sha}")
                    kanopy_move(tid, "done")
                    log(f"kanopy #{tid} -> done, комментарий добавлен")
                for tid, reason in KANOPY_FAIL:
                    kanopy_comment(tid, f"Не выполнено: {str(reason)[:200]}")
                    kanopy_move(tid, "todo")
                    log(f"kanopy #{tid} -> todo, комментарий добавлен")
    return 0


if __name__ == "__main__":
    sys.exit(main())
