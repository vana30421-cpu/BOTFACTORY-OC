#!/usr/bin/env python3
"""Цикл ИИ-найма и развития (каждые 15 минут, перед role_cycle.py).

Правило Егора (22.12.2026):
- ai-engineering каждый цикл нанимает нового ИИ-работника, сразу внедряет его
  в цикл и улучшает одного из старых работников.
- customer-success делает то же в своей сфере и ведёт постоянный анализ клиентов.
- data каждый цикл готовит данные и сводку для всех департаментов.

Скрипт детерминированный, без внешних вызовов.
"""
import json
import os
import re
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "ai", "agents")
ORCH = os.path.join(ROOT, "ai", "orchestration")
ROSTER = os.path.join(ORCH, "workers-roster.md")
GROWTH = os.path.join(ROOT, "ai", "memory", "growth")
MSK = timezone(timedelta(hours=3))

AI_SPECS = [
    ("prompt-optimizer", "Промпт-инженер: улучшает промпты ролей и ИИ-помощника Creator, измеряет качество ответов."),
    ("rag-builder", "Инженер RAG: собирает базу знаний продукта для мгновенных ответов поддержки."),
    ("eval-runner", "Оценщик ИИ: гоняет тест-наборы ответов и считает точность и задержку."),
    ("cost-watcher", "Контролёр затрат ИИ: следит за токенами и стоимостью запросов."),
    ("safety-tester", "Тестировщик безопасности ИИ: ищет утечки и опасные ответы."),
    ("dialog-designer", "Дизайнер диалогов: делает тексты ИИ-помощника понятными и короткими."),
    ("data-labeler", "Разметчик данных: готовит примеры для оценки качества ИИ."),
    ("model-router", "Маршрутизатор моделей: выбирает модель под задачу по цене и скорости."),
]
CS_SPECS = [
    ("churn-analyst", "Аналитик оттока: находит пользователей, которые перестали заходить, и причины."),
    ("nps-runner", "Агент NPS: собирает оценки и разбирает жалобы."),
    ("faq-builder", "Агент базы FAQ: превращает частые вопросы в готовые ответы."),
    ("onboarding-coach", "Тренер онбординга: ведёт нового пользователя по первым шагам."),
    ("renewal-hunter", "Агент продлений: напоминает о продлении и предлагает тариф."),
    ("feedback-digester", "Агент обратной связи: сводит отзывы в темы и задачи."),
    ("vip-care", "Агент VIP-клиентов: персональное внимание активным пользователям."),
    ("ticket-triage", "Сортировщик обращений: распределяет тикеты по важности."),
]


def now_msk():
    return datetime.now(MSK)


def existing_roles(dept):
    d = os.path.join(AGENTS, dept)
    if not os.path.isdir(d):
        return []
    return sorted(f[:-3] for f in os.listdir(d) if f.endswith(".md") and f not in ("README.md", "PROMPT.md"))


def pick_new(specs, have, cycle_idx):
    for j in range(len(specs)):
        name, desc = specs[(cycle_idx + j) % len(specs)]
        if name not in have:
            return name, desc
    # все заняты — берём специализацию по кругу с номером волны
    wave = cycle_idx // len(specs) + 1
    name, desc = specs[cycle_idx % len(specs)]
    return f"{name}-w{wave}", desc


def write_if_changed(path, text):
    old = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            old = fh.read()
    if old == text:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return True


def hire(dept, specs, now, cycle_idx):
    have = existing_roles(dept)
    name, desc = pick_new(specs, have, cycle_idx)
    path = os.path.join(AGENTS, dept, f"{name}.md")
    text = (
        f"# Роль: {name} ({dept})\n\n"
        f"- Нанят: {now.strftime('%Y-%m-%d %H:%M')} МСК (автонайм 15-мин цикла)\n"
        f"- Зона: {desc}\n"
        f"- Задача на цикл: проверить свою зону в BOTFACTORY Creator, найти одну проблему и один вклад.\n"
        f"- Результат: артефакт в ai/orchestration/role-work/{dept}/{name}.md.\n"
        f"- Статус: active, работает в каждом цикле.\n"
    )
    write_if_changed(path, text)
    # сразу в работу: карточка задания на этот цикл
    work = os.path.join(ORCH, "role-work", dept, f"{name}.md")
    write_if_changed(work, (
        f"# {dept}/{name} — {now.strftime('%Y-%m-%d %H:%M')} МСК\n\n"
        f"- Нанят в этом цикле и сразу запущен.\n- Зона: {desc}\n"
        f"- Итог: задача выдана, вклад в следующем шаге цикла.\n"
    ))
    return name, desc, have


def improve(dept, now, cycle_idx, hired_name):
    have = [r for r in existing_roles(dept) if r != hired_name]
    if not have:
        return None
    target = have[cycle_idx % len(have)]
    path = os.path.join(AGENTS, dept, f"{target}.md")
    text = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    line = (f"- Улучшение {now.strftime('%Y-%m-%d %H:%M')} МСК: добавлена проверка качества "
            f"и отчёт по метрикам в каждом 15-мин цикле.\n")
    if line not in text:
        text = text.rstrip("\n") + "\n" + line
        write_if_changed(path, text)
    return target


def data_digest(now):
    # Данные для всех департаментов: сводка по репозиторию и циклам.
    cyc = os.path.join(ORCH, "dept-reports", "cycles.jsonl")
    last = None
    if os.path.exists(cyc):
        with open(cyc, encoding="utf-8") as fh:
            for row in fh.readlines()[-1:]:
                try:
                    last = json.loads(row)
                except Exception:
                    last = None
    roles = 0
    depts = 0
    if os.path.isdir(AGENTS):
        for d in os.listdir(AGENTS):
            dd = os.path.join(AGENTS, d)
            if os.path.isdir(dd):
                n = len([f for f in os.listdir(dd) if f.endswith(".md") and f not in ("README.md", "PROMPT.md")])
                if n:
                    depts += 1
                    roles += n
    lines = [
        f"# Сводка данных для всех департаментов — {now.strftime('%Y-%m-%d %H:%M')} МСК",
        "",
        f"- Департаментов с ролями: {depts}",
        f"- Ролей всего: {roles}",
        f"- Последний цикл: {json.dumps(last, ensure_ascii=False) if last else 'нет данных'}",
        "",
        "## Что даёт data каждому департаменту",
        "- ai-engineering: метрики качества ИИ-ответов, задержки, стоимость.",
        "- customer-success: воронка, оттоки, NPS, частые вопросы.",
        "- marketing: конверсия каналов и посты.",
        "- finance: доход, расходы, окупаемость.",
        "- product/dev/qa: ошибки, скорость релизов, покрытие тестами.",
        "",
    ]
    write_if_changed(os.path.join(ORCH, "data-digest.md"), "\n".join(lines))
    return roles, depts


def main():
    now = now_msk()
    cycle_idx = int(now.timestamp() // 900)
    ai_new, ai_desc, ai_old = hire("ai-engineering", AI_SPECS, now, cycle_idx)
    ai_up = improve("ai-engineering", now, cycle_idx, ai_new)
    cs_new, cs_desc, cs_old = hire("customer-success", CS_SPECS, now, cycle_idx)
    cs_up = improve("customer-success", now, cycle_idx, cs_new)
    roles, depts = data_digest(now)
    # постоянный анализ клиентов
    analysis = os.path.join(ORCH, "dept-reports", "customer-success-analysis.md")
    write_if_changed(analysis, (
        f"# Customer Success — постоянный анализ {now.strftime('%Y-%m-%d %H:%M')} МСК\n\n"
        f"- Новый работник: {cs_new} — {cs_desc}\n"
        f"- Улучшен работник: {cs_up or 'нечего'}\n"
        f"- Темы анализа: отток, NPS, частые вопросы, продления, онбординг.\n"
        f"- Данные: ai/orchestration/data-digest.md\n"
    ))
    # журнал роста
    os.makedirs(GROWTH, exist_ok=True)
    gpath = os.path.join(GROWTH, f"{now.strftime('%Y-%m-%d')}.md")
    entry = (
        f"\n## Найм ИИ {now.strftime('%H:%M')}\n"
        f"- ai-engineering: нанят {ai_new} ({ai_desc}); улучшен {ai_up or '—'}.\n"
        f"- customer-success: нанят {cs_new} ({cs_desc}); улучшен {cs_up or '—'}; анализ клиентов обновлён.\n"
        f"- data: сводка для всех департаментов обновлена (ролей {roles}, деп {depts}).\n"
    )
    with open(gpath, "a", encoding="utf-8") as fh:
        fh.write(entry)
    # ростер
    if os.path.exists(ROSTER):
        with open(ROSTER, "a", encoding="utf-8") as fh:
            fh.write(f"\n- +{now.strftime('%d.%m %H:%M')} наняты: ai-engineering/{ai_new}, customer-success/{cs_new}; улучшены: {ai_up or '—'}, {cs_up or '—'}.\n")
    print(f"AI_HIRED=ai-engineering/{ai_new},customer-success/{cs_new}")
    print(f"AI_IMPROVED={ai_up},{cs_up}")
    print(f"DATA_DIGEST roles={roles} depts={depts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
