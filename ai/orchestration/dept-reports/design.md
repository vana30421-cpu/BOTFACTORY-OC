# Отчёт департамента design

- Время (МСК): 2026-12-20 18:21
- Ролей в департаменте: 10
- Задач в очереди: 0
- Проверено файлов: 102
- Проверено строк: 439465
- Найдено: 16
- Изменено файлов: 0

## Итог цикла
Design: 102 файлов, 439465 строк, находок 16.

## Находки (файл:строка)
- PNG упоминаний: 17
- creatorbot_topup_fixed.js:6334: PNG widget fallback — const pngMatch = getPath.match(/^\/widget\/(\d+)\.png$/);
- tools/widget-wm-check.cjs:5: PNG widget fallback — const r = await fetch(`${BASE}/widget/28.png`);
- oc-repo/ai/orchestration/workers-roster.md:54: PNG widget fallback — - +автоматизация tools/cycle-fast-check.cjs — HTTP-проверка staging (/, /mini, /
- oc-repo/ai/orchestration/workers-roster.md:64: PNG widget fallback — - +автоматизация tools/widget-wm-check.cjs — скачивает /widget/28.png со staging
- oc-repo/ai/memory/cycles/2026-12-19-1315.md:6: PNG widget fallback — - Виджет-эндпоинт живой: `/widget/{5,23,27,28}.png` → 200, 6.0–6.4 КБ.
- ASCII/emoji таблиц: 20
- Много ASCII-таблиц: 20

## Задачи в работу
- Убрать PNG widget fallback — 15 мест — готово, когда: widget только HTML

## Находка
PNG упоминаний: 17; creatorbot_topup_fixed.js:6334: PNG widget fallback — const pngMatch = getPath.match(/^\/widget\/(\d+)\.png$/);; tools/widget-wm-check.cjs:5: PNG widget fallback — const r = await fetch(`${BASE}/widget/28.png`);; oc-repo/ai/orchestration/workers-roster.md:54: PNG widget fallback — - +автоматизация tools/cycle-fast-check.cjs — HTTP-проверка staging (/, /mini, /; oc-repo/ai/orchestration/workers-roster.md:64: PNG widget fallback — - +автоматизация tools/widget-wm-check.cjs — скачивает /widget/28.png со staging; oc-repo/ai/memory/cycles/2026-12-19-1315.md:6: PNG widget fallback — - Виджет-эндпоинт живой: `/widget/{5,23,27,28}.png` → 200, 6.0–6.4 КБ.; ASCII/emoji таблиц: 20; Много ASCII-таблиц: 20
