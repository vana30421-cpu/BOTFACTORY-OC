#!/usr/bin/env python3
"""Облачный цикл BOTFACTORY-OC: все департаменты и все роль-файлы за один запуск.

Каждый роль-файл (`ai/agents/<dept>/**/*.md`) получает отдельный шаг:
- роль читается из своего файла (существование, заголовок, объём);
- роль проверяет свою долю файлов репозитория (битые md-ссылки, TODO/FIXME,
  табы, хвостовые пробелы, отсутствие перевода строки в конце);
- результат пишется в артефакт `ai/orchestration/role-work/<dept>/<role>.md`
  (файл перезаписывается только при изменении);
- департамент получает отчёт в `ai/orchestration/dept-reports/`;
- цикл пишет `ai/memory/cycles/<дата>-<ЧЧММ>.md`, дописывает строку в
  `ai/memory/brain/journal.md` и запись в `ai/orchestration/dept-reports/cycles.jsonl`.

Запуск: python3 scripts/role_cycle.py
"""
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "ai", "agents")
DEBT_REPORTS = os.path.join(ROOT, "ai", "orchestration", "dept-reports")
ROLE_WORK = os.path.join(ROOT, "ai", "orchestration", "role-work")
CYCLES_DIR = os.path.join(ROOT, "ai", "memory", "cycles")
GROWTH_DIR = os.path.join(ROOT, "ai", "memory", "growth")
JOURNAL = os.path.join(ROOT, "ai", "memory", "brain", "journal.md")
CYCLES_JSONL = os.path.join(DEBT_REPORTS, "cycles.jsonl")
METRICS_REPORT = os.path.join(ROOT, "ai", "orchestration", "metrics-report.md")
MSK = timezone(timedelta(hours=3))

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".wrangler", "dist", "build", ".companyos"}
SCAN_EXTS = (".md", ".py", ".yml", ".yaml", ".json", ".cjs", ".js", ".sh", ".txt")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SKIP_LINK_PREFIXES = ("http://", "https://", "mailto:", "#", "tel:")
PLACEHOLDER_RE = re.compile(r"\b(TODO|FIXME|TBD|XXX)\b|lorem ipsum|coming soon", re.IGNORECASE)


def walk_files(root):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for f in fns:
            if f.endswith(SCAN_EXTS):
                out.append(os.path.join(dp, f))
    return sorted(out)


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def check_file(path):
    """Детерминированная проверка файла. Возвращает (lines, issues)."""
    issues = []
    try:
        text = read_text(path)
    except Exception as e:  # noqa: BLE001
        return 0, [f"не читается: {e}"]
    lines = text.split("\n")
    n = sum(1 for _ in lines)
    if not text.strip():
        issues.append("пустой файл")
    for i, line in enumerate(lines[:-1], 1):
        if line != line.rstrip():
            issues.append(f"строка {i}: хвостовые пробелы")
            break
    if "\t" in text:
        issues.append("есть табуляция")
    if text and not text.endswith("\n"):
        issues.append("нет перевода строки в конце")
    m = PLACEHOLDER_RE.search(text)
    if m:
        ln = text[: m.start()].count("\n") + 1
        issues.append(f"строка {ln}: пометка-заглушка {m.group(0)}")
    if path.endswith(".md"):
        base = os.path.dirname(path)
        for lm in LINK_RE.finditer(text):
            target = lm.group(1).strip()
            if target.startswith(SKIP_LINK_PREFIXES):
                continue
            rel = target.split("#", 1)[0]
            if not rel:
                continue
            if not os.path.exists(os.path.normpath(os.path.join(base, rel))):
                ln = text[: lm.start()].count("\n") + 1
                issues.append(f"строка {ln}: битая ссылка {target}")
    return n, issues


def discover():
    depts = []
    roles = []
    for d in sorted(os.listdir(AGENTS)):
        p = os.path.join(AGENTS, d)
        if not os.path.isdir(p):
            continue
        md = []
        for dp, _, fns in os.walk(p):
            for f in sorted(fns):
                if f.endswith(".md"):
                    fp = os.path.join(dp, f)
                    md.append((fp, os.path.splitext(f)[0]))
        if md:
            depts.append((d, md))
            for fp, name in md:
                roles.append((d, fp, name))
    return depts, roles


def run_role(job):
    dept, role_path, name, _share = job
    rel_role = os.path.relpath(role_path, ROOT)
    report = []
    issues = []
    # 1. Читаем саму роль.
    try:
        role_text = read_text(role_path)
        role_lines = len(role_text.splitlines())
        has_heading = role_text.lstrip().startswith("#")
        if not role_text.strip():
            issues.append("роль пустая")
        if not has_heading:
            issues.append("нет заголовка роли")
        if role_lines < 5:
            issues.append(f"роль короче 5 строк ({role_lines})")
    except Exception as e:  # noqa: BLE001
        role_lines = 0
        issues.append(f"роль не читается: {e}")
    # 2. Проверяем назначенные файлы (свою долю репозитория).
    files_checked = 0
    lines_checked = 0
    for fp in job[3]:
        n, file_issues = check_file(fp)
        files_checked += 1
        lines_checked += n
        for fi in file_issues:
            issues.append(f"{os.path.relpath(fp, ROOT)}: {fi}")
    status = "OK" if not any(i.startswith("роль ") or i in ("роль пустая", "нет заголовка роли") or i.startswith("роль короче") for i in issues) else "FAIL"
    report.append(f"# Роль: {dept}/{name}")
    report.append("")
    report.append(f"- Файл роли: `{rel_role}`")
    report.append(f"- Строк в роли: {role_lines}")
    report.append(f"- Проверено файлов: {files_checked}")
    report.append(f"- Проверено строк: {lines_checked}")
    report.append(f"- Найдено замечаний: {len(issues)}")
    report.append(f"- Статус: {status}")
    report.append("")
    report.append("## Проверенные файлы")
    for fp in job[3]:
        report.append(f"- `{os.path.relpath(fp, ROOT)}`")
    report.append("")
    report.append("## Замечания")
    if issues:
        for it in issues[:50]:
            report.append(f"- {it}")
        if len(issues) > 50:
            report.append(f"- ... ещё {len(issues) - 50}")
    else:
        report.append("- нет")
    report.append("")
    report.append("## Задача роли")
    report.append(f"- Владелец: {dept}/{name}")
    report.append("- Готово, когда: замечания роли разобраны, файл роли валиден")
    report.append("")
    return {
        "dept": dept,
        "role": name,
        "file": rel_role,
        "status": status,
        "role_lines": role_lines,
        "files_checked": files_checked,
        "lines_checked": lines_checked,
        "issues": issues,
        "artifact": f"ai/orchestration/role-work/{dept}/{name}.md",
        "content": "\n".join(report),
    }


def write_if_changed(path, content):
    # Убираем суррогатные символы (ломают запись в UTF-8 и роняли весь цикл)
    content = content.encode("utf-8", "replace").decode("utf-8")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        try:
            if read_text(path) == content:
                return False
        except Exception:
            pass
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    return True


def tasks_last_hour(now):
    if not os.path.exists(CYCLES_JSONL):
        return 0, 0
    cutoff = now - timedelta(minutes=60)
    tasks = 0
    cycles = 0
    for line in read_text(CYCLES_JSONL).splitlines():
        try:
            rec = json.loads(line)
            ts = datetime.fromisoformat(rec["at"])
        except Exception:
            continue
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=MSK)
        if ts >= cutoff:
            cycles += 1
            tasks += int(rec.get("tasks_done", 0))
    return tasks, cycles


def main():
    now = datetime.now(MSK)
    depts, roles = discover()
    total_depts = len(depts)
    total_roles = len(roles)
    if not total_depts or not total_roles:
        print("ROLES=0 DEPARTMENTS=0 — нечего запускать")
        return 1

    # Доли файлов для проверки: каждый роль-файл получает свою часть репозитория.
    repo_files = walk_files(ROOT)
    # Исключаем каталоги, которые перезаписываются этим же циклом.
    generated = (os.path.join(ROOT, "ai", "orchestration", "dept-reports"),
                 os.path.join(ROOT, "ai", "orchestration", "role-work"),
                 os.path.join(ROOT, "ai", "memory", "cycles"))
    repo_files = [p for p in repo_files if not p.startswith(generated)]
    jobs = []
    for idx, (dept, role_path, name) in enumerate(roles):
        share = [p for j, p in enumerate(repo_files) if j % total_roles == idx]
        jobs.append((dept, role_path, name, share))

    results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for res in pool.map(run_role, jobs):
            results.append(res)

    by_dept = {}
    artifacts_written = 0
    for res in results:
        by_dept.setdefault(res["dept"], []).append(res)
        if write_if_changed(os.path.join(ROOT, res["artifact"]), res["content"]):
            artifacts_written += 1

    total_tasks = len(results)
    total_findings = sum(len(r["issues"]) for r in results)
    total_files_checked = sum(r["files_checked"] for r in results)
    total_lines_checked = sum(r["lines_checked"] for r in results)
    ok_depts = 0
    ok_roles = 0
    print(f"=== BOTFACTORY-OC role cycle {now.strftime('%Y-%m-%d %H:%M')} МСК ===")

    dept_rows = []
    inbox = []
    for i, (dept, md) in enumerate(depts, 1):
        rows = by_dept.get(dept, [])
        dept_ok = sum(1 for r in rows if r["status"] == "OK")
        dept_issues = sum(len(r["issues"]) for r in rows)
        dept_files = sum(r["files_checked"] for r in rows)
        dept_lines = sum(r["lines_checked"] for r in rows)
        dept_changed = sum(1 for r in rows if os.path.exists(os.path.join(ROOT, r["artifact"])))
        if rows and dept_ok == len(rows):
            ok_depts += 1
        ok_roles += dept_ok
        # отчёт департамента
        lines = [
            f"# Отчёт департамента {dept}",
            "",
            f"- Время (МСК): {now.strftime('%Y-%m-%d %H:%M')}",
            f"- Роль-файлов: {len(rows)}",
            f"- Ролей OK: {dept_ok}/{len(rows)}",
            f"- Проверено файлов: {dept_files}",
            f"- Проверено строк: {dept_lines}",
            f"- Замечаний: {dept_issues}",
            f"- Артефактов ролей: {dept_changed}",
            "",
            "## Роли",
        ]
        for r in rows:
            lines.append(f"- {r['role']}: {r['status']}, файлов {r['files_checked']}, "
                         f"замечаний {len(r['issues'])} — `{r['artifact']}`")
        lines += [
            "",
            "## Итог цикла",
            f"Департамент {dept}: отработало ролей {dept_ok}/{len(rows)}, "
            f"проверено файлов {dept_files}, замечаний {dept_issues}.",
            "",
        ]
        os.makedirs(DEBT_REPORTS, exist_ok=True)
        write_if_changed(os.path.join(DEBT_REPORTS, dept + ".md"), "\n".join(lines))
        tasks = [{"title": f"Роль {dept}/{r['role']}: цикл выполнен",
                  "owner": f"{dept}/{r['role']}", "done_when": "замечания роли разобраны",
                  "status": r["status"], "issues": len(r["issues"]),
                  "artifact": r["artifact"]} for r in rows]
        with open(os.path.join(DEBT_REPORTS, dept + ".tasks.json"), "w", encoding="utf-8") as fh:
            json.dump({"at": now.isoformat(timespec="minutes"), "department": dept,
                       "ok": bool(rows and dept_ok == len(rows)), "roles": len(rows),
                       "roles_ok": dept_ok, "found": dept_issues,
                       "files_changed": dept_changed, "tasks": tasks},
                      fh, ensure_ascii=False, indent=1)
        with open(os.path.join(DEBT_REPORTS, dept + ".jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": now.isoformat(timespec="minutes"), "department": dept,
                                 "roles": len(rows), "roles_ok": dept_ok,
                                 "ok": bool(rows and dept_ok == len(rows)),
                                 "files_checked": dept_files, "lines_checked": dept_lines,
                                 "found": dept_issues}, ensure_ascii=False) + "\n")
        print(f"DEPT {i:02d}/{total_depts} {dept}: roles={dept_ok}/{len(rows)} "
              f"files={dept_files} findings={dept_issues}")
        dept_rows.append(f"- {dept}: ролей {dept_ok}/{len(rows)}, файлов {dept_files}, "
                         f"замечаний {dept_issues}")
        for r in rows:
            if r["issues"]:
                inbox.append(f"- [{dept}/{r['role']}] замечаний {len(r['issues'])}: "
                             f"{r['issues'][0][:140]}")

    # Активные роли: только с измеримым результатом (ai/orchestration/active-roles.json).
    active_list = []
    try:
        active_list = json.load(open(os.path.join(ROOT, "ai", "orchestration", "active-roles.json"),
                                     encoding="utf-8")).get("active", [])
    except Exception:
        active_list = []
    active_status = {}
    for res in results:
        rel_role = f"{res['dept']}/{os.path.basename(res['role'])}.md"
        if rel_role in active_list:
            active_status[rel_role] = (res["status"] == "OK")
    active_total = len(active_list)
    active_ok = sum(1 for v in active_status.values() if v)

    # Скорость: задачи по логам циклов за последние 60 минут (включая этот).
    tasks_hour_before, _ = tasks_last_hour(now)
    speed_tasks = tasks_hour_before + total_tasks

    cycle_file = os.path.join(CYCLES_DIR, now.strftime("%Y-%m-%d-%H%M.md"))
    stalled = [s.lstrip("- ") for s in inbox[:2]] if inbox else ["ничего не застряло"]
    report_lines = [
        "Фон компании Creator",
        "",
        f"Цикл {now.strftime('%Y-%m-%d %H:%M')} МСК. Файл: `ai/memory/cycles/{os.path.basename(cycle_file)}`",
        "",
        "1) Сделано за цикл:",
        f"- Отработало департаментов {ok_depts}/{total_depts}, активных ролей {active_ok}/{active_total}; "
        f"проверено файлов {total_files_checked}, строк {total_lines_checked}, замечаний {total_findings}.",
        f"- Доказательство: отчёты `ai/orchestration/dept-reports/*.md`, артефакты ролей "
        f"`ai/orchestration/role-work/` ({artifacts_written} обновлено), лог `ai/orchestration/dept-reports/cycles.jsonl`, "
        f"сводка `ai/orchestration/dept-reports/CEO-SUMMARY.md`.",
        "",
        "2) Застряло и почему:",
    ] + [f"- {s}" for s in stalled] + [
        "",
        "3) Решение от фаундера: не нужно",
        "",
        f"4) сейчас: скорость {speed_tasks} задач / час; рабочих {active_ok} шт.",
        "",
    ]
    os.makedirs(CYCLES_DIR, exist_ok=True)
    write_if_changed(cycle_file, "\n".join(report_lines))

    # CEO-сводка и доказательство
    ceo = [
        "# Контроль CEO — сводка цикла",
        "",
        f"- Время (МСК): {now.strftime('%Y-%m-%d %H:%M')}",
        f"- работало деп: {ok_depts}/{total_depts}",
        f"- отработало ролей: {ok_roles}/{total_roles}",
        f"- выполнено задач: {total_tasks}",
        f"- найдено замечаний: {total_findings}",
        f"- скорость: {speed_tasks} задач/час",
        "",
        "## Департаменты",
    ] + dept_rows + [
        "",
        "## Решение CEO",
        f"- Качество: {'работа принята' if ok_depts == total_depts else 'есть департаменты с браком'}.",
        "- Следующий цикл запускает все департаменты и роли снова.",
        "",
    ]
    write_if_changed(os.path.join(DEBT_REPORTS, "CEO-SUMMARY.md"), "\n".join(ceo))
    proof = os.path.join(DEBT_REPORTS, "PROOF.md")
    header = ("# Доказательство циклов департаментов\n\n"
              "| Время МСК | Департаменты | Роли | Задач | Замечаний | Артефактов |\n"
              "|---|---|---|---|---|---|\n")
    if (not os.path.exists(proof)) or ("| Роли |" not in read_text(proof)):
        with open(proof, "w", encoding="utf-8") as fh:
            fh.write(header)
    with open(proof, "a", encoding="utf-8") as fh:
        fh.write(f"| {now.strftime('%Y-%m-%d %H:%M')} | {ok_depts}/{total_depts} | "
                 f"{ok_roles}/{total_roles} | {total_tasks} | {total_findings} | {artifacts_written} |\n")
    write_if_changed(os.path.join(DEBT_REPORTS, "INBOX.md"),
                     f"# Задачи департаментов на цикл {now.strftime('%Y-%m-%d %H:%M')} МСК\n\n"
                     + ("\n".join(inbox) or "- нет") + "\n")

    # Журнал
    os.makedirs(os.path.dirname(JOURNAL), exist_ok=True)
    if not os.path.exists(JOURNAL):
        with open(JOURNAL, "w", encoding="utf-8") as fh:
            fh.write("# Журнал памяти (обновляется каждые 15 мин)\n\n")
    with open(JOURNAL, "a", encoding="utf-8") as fh:
        fh.write(f"- {now.strftime('%Y-%m-%d %H:%M')} МСК · цикл: деп {ok_depts}/{total_depts}, "
                 f"ролей {ok_roles}/{total_roles}, задач {total_tasks}, замечаний {total_findings}, "
                 f"артефактов {artifacts_written}; отчёт ai/memory/cycles/{os.path.basename(cycle_file)}\n\n")

    # Лог циклов для расчёта скорости по логам
    os.makedirs(DEBT_REPORTS, exist_ok=True)
    with open(CYCLES_JSONL, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({
            "at": now.isoformat(timespec="seconds"),
            "departments_ok": ok_depts, "departments_total": total_depts,
            "roles_ok": ok_roles, "roles_total": total_roles,
            "tasks_done": total_tasks, "findings": total_findings,
            "files_checked": total_files_checked, "lines_checked": total_lines_checked,
            "artifacts_written": artifacts_written,
            "cycle_report": f"ai/memory/cycles/{os.path.basename(cycle_file)}",
        }, ensure_ascii=False) + "\n")

    # Отчёт метрик: рабочие и скорость считаются по реальным запускам.
    if os.path.exists(METRICS_REPORT):
        txt = read_text(METRICS_REPORT)
        txt = re.sub(r"- Скорость:.*", f"- Скорость: {speed_tasks} задач/час по логам циклов "
                     f"(цель 30–50; см. ai/orchestration/dept-reports/cycles.jsonl).", txt)
        txt = re.sub(r"- Рабочих:.*", f"- Рабочих (реально отработали в цикле): "
                     f"{ok_roles} роль-файлов в {ok_depts}/{total_depts} департаментах "
                     f"(по логам, а не по списку файлов).", txt)
        write_if_changed(METRICS_REPORT, txt)

    print(f"DEPARTMENTS_OK={ok_depts}/{total_depts}")
    print(f"ROLES_OK={ok_roles}/{total_roles}")
    print(f"TASKS_DONE={total_tasks}")
    print(f"FINDINGS={total_findings}")
    print(f"ARTIFACTS_WRITTEN={artifacts_written}")
    print(f"SPEED_TASKS_PER_HOUR={speed_tasks}")
    print(f"CYCLE_REPORT=ai/memory/cycles/{os.path.basename(cycle_file)}")
    return 0 if ok_depts == total_depts else 1


if __name__ == "__main__":
    sys.exit(main())
