# Отчёт департамента research

- Время (МСК): 2026-12-20 18:33
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 108
- Проверено строк: 439776
- Найдено: 5
- Изменено файлов: 0
- Модель: no-model

## Итог цикла
Research: 108 файлов, 439776 строк, находок 5.

## Находки (файл:строка)
- TODO/FIXME/XXX/HACK: 21
- oc-repo/scripts/dept_runner.py:384: if len(nxt.strip()) < 20 or "TODO" in nxt or "placeholder" in nxt.lower():
- oc-repo/scripts/dept_runner.py:554: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO
- oc-repo/scripts/dept_runner.py:555: findings.append(f"Пустых/TODO строк: {len(empty)}")
- oc-repo/scripts/dept_runner.py:738: todo_hits = grep(r"(TODO|FIXME|XXX|HACK)", BOTFACTORY_ROOT, (".js", ".cjs", ".md
- oc-repo/scripts/dept_runner.py:743: findings.append(f"TODO/FIXME/XXX/HACK: {len(todo_hits)}")

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. TODO/FIXME/XXX/HACK: 21; oc-repo/scripts/dept_runner.py:384: if len(nxt.strip()) < 20 or "TODO" in nxt or "placeholder" in nxt.lower():; oc-repo/scripts/dept_runner.py:554: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO; oc-repo/scripts/dept_runner.py:555: findings.append(f"Пустых/TODO строк: {len(empty)}"); oc-repo/scripts/dept_runner.py:738: todo_hits = grep(r"(TODO|FIXME|XXX|HACK)", BOTFACTORY_ROOT, (".js", ".cjs", ".md; oc-repo/scripts/dept_runner.py:743: findings.append(f"TODO/FIXME/XXX/HACK: {len(todo_hits)}")
