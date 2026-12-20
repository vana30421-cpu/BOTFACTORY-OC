# Отчёт департамента research

- Время (МСК): 2026-12-20 18:53
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 108
- Проверено строк: 439776
- Найдено: 5
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Research: 108 файлов, 439776 строк, находок 5.

## Находки (файл:строка)
- TODO/FIXME/XXX/HACK: 19
- oc-repo/scripts/dept_runner.py:556: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO
- oc-repo/scripts/dept_runner.py:557: findings.append(f"Пустых/TODO строк: {len(empty)}")
- oc-repo/scripts/dept_runner.py:751: # не считаем находками сами шаблоны поиска TODO в сканерах
- oc-repo/scripts/dept_runner.py:758: findings.append(f"TODO/FIXME/XXX/HACK: {len(todo_hits)}")
- oc-repo/scripts/dept_runner.py:763: tasks.append({"title": "Разобрать TODO/FIXME", "why": f"{len(todo_hits)} пометок
- scripts/dept_runner.py: фильтр самоссылок TODO добавлен

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. TODO/FIXME/XXX/HACK: 19; oc-repo/scripts/dept_runner.py:556: empty = [i for i, l in enumerate(lines, 1) if l.strip() in ("", "TODO", "// TODO; oc-repo/scripts/dept_runner.py:557: findings.append(f"Пустых/TODO строк: {len(empty)}"); oc-repo/scripts/dept_runner.py:751: # не считаем находками сами шаблоны поиска TODO в сканерах; oc-repo/scripts/dept_runner.py:758: findings.append(f"TODO/FIXME/XXX/HACK: {len(todo_hits)}"); oc-repo/scripts/dept_runner.py:763: tasks.append({"title": "Разобрать TODO/FIXME", "why": f"{len(todo_hits)} пометок; scripts/dept_runner.py: фильтр самоссылок TODO добавлен
