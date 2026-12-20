# Отчёт департамента research

- Время (МСК): 2026-12-20 18:45
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 15
- Проверено строк: 619
- Найдено: 5
- Изменено файлов: 0
- Модель: no-model

## Итог цикла
Research: 15 файлов, 619 строк, находок 5.

## Находки (файл:строка)
- TODO/FIXME/XXX/HACK: 17
- scripts/check-conventions.py:22: PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b|lorem ipsum|coming soon",
- scripts/dept_runner.py:384: if len(nxt.strip()) < 20 or "TODO" in nxt or "placeholder" in nxt.lower():
- scripts/dept_runner.py:554: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO
- scripts/dept_runner.py:555: findings.append(f"Пустых/TODO строк: {len(empty)}")
- scripts/dept_runner.py:738: todo_hits = grep(r"(TODO|FIXME|XXX|HACK)", BOTFACTORY_ROOT, (".js", ".cjs", ".md

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. TODO/FIXME/XXX/HACK: 17; scripts/check-conventions.py:22: PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b|lorem ipsum|coming soon",; scripts/dept_runner.py:384: if len(nxt.strip()) < 20 or "TODO" in nxt or "placeholder" in nxt.lower():; scripts/dept_runner.py:554: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO; scripts/dept_runner.py:555: findings.append(f"Пустых/TODO строк: {len(empty)}"); scripts/dept_runner.py:738: todo_hits = grep(r"(TODO|FIXME|XXX|HACK)", BOTFACTORY_ROOT, (".js", ".cjs", ".md
