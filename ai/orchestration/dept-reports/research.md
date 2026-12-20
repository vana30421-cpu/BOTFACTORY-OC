# Отчёт департамента research

- Время (МСК): 2026-12-20 20:46
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 110
- Проверено строк: 439819
- Найдено: 5
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Research: 110 файлов, 439819 строк, находок 5.

## Находки (файл:строка)
- TODO/FIXME/XXX/HACK: 20
- oc-repo/scripts/dept_runner.py:581: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO
- oc-repo/scripts/dept_runner.py:582: findings.append(f"Пустых/TODO строк: {len(empty)}")
- oc-repo/scripts/dept_runner.py:801: # не считаем находками сами шаблоны поиска TODO в сканерах
- oc-repo/scripts/dept_runner.py:808: findings.append(f"TODO/FIXME/XXX/HACK: {len(todo_hits)}")
- oc-repo/scripts/dept_runner.py:813: tasks.append({"title": "Разобрать TODO/FIXME", "why": f"{len(todo_hits)} пометок
- scripts/dept_runner.py: фильтр самоссылок TODO добавлен

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. TODO/FIXME/XXX/HACK: 20; oc-repo/scripts/dept_runner.py:581: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO; oc-repo/scripts/dept_runner.py:582: findings.append(f"Пустых/TODO строк: {len(empty)}"); oc-repo/scripts/dept_runner.py:801: # не считаем находками сами шаблоны поиска TODO в сканерах; oc-repo/scripts/dept_runner.py:808: findings.append(f"TODO/FIXME/XXX/HACK: {len(todo_hits)}"); oc-repo/scripts/dept_runner.py:813: tasks.append({"title": "Разобрать TODO/FIXME", "why": f"{len(todo_hits)} пометок; scripts/dept_runner.py: фильтр самоссылок TODO добавлен
