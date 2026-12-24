# Деплой kanopy без потерь шагов (правило, 24.12.2026)

Порядок один и тот же, ничего не пропускать:

1. Правки в `/mnt/archil/buffy/work/kanopy`, затем `node --check static/utils.js` и `python3 -m py_compile kanopy/*.py`.
2. Поднять версию кэша в `static/sw.js` (`kanopy-shell-vN` +1).
3. Проверить новую логику локально на временной SQLite: `KANOPY_DATABASE=/tmp/kbt.db python3 - <<EOF ...`.
4. `git add -A && git commit -m "..." && git push origin HEAD` (remote уже с токеном).
5. Render: https://dashboard.render.com/web/srv-dcmk2d4s728c73968e80 → Manual Deploy → Deploy latest commit. Без этого пуш ничего не меняет на сайте.
6. Проверить живой сервер: `curl https://kanopy.onrender.com/ | grep -c <новая метка>`, затем вызвать изменённый API с cookie из `~/.kanopy-cli.json`.
7. Только после этого говорить Егору «задеплоено и проверено».

Backend-код требует Python 3.12+ (Docker), локальный python3 3.11 не компилирует `kanopy/app.py` из-за f-string: проверять `reports.py` и `kanban.py` отдельно, синтаксис app.py сверять глазами.
