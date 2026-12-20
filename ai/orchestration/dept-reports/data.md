# Отчёт департамента data

- Время (МСК): 2026-12-20 20:46
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 104
- Проверено строк: 439508
- Найдено: 7
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Data: 104 файлов, 439508 строк, находок 7.

## Находки (файл:строка)
- SQL/D1 упоминаний: 40
- SQL-файлов: 0
- test-base.js:720: возможная интерполяция в SQL — "SELECT " +
- test-base.js:954: возможная интерполяция в SQL — "SELECT COUNT(*) AS users, " +
- test-base.js:975: возможная интерполяция в SQL — "SELECT COALESCE(SUM(amount), 0) AS income_today " +
- test-base.js:1283: возможная интерполяция в SQL — await _mig("UPDATE creators SET userId = ? WHERE userId = ?", `LOGS_${newId}`, `
- test-base.js:1341: возможная интерполяция в SQL — const sql = "UPDATE creators SET data = json_set(data, '$.bots', json((SELECT js
- ai/agents/data/analytics-engineer-agent.md: правило параметризации SQL

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. SQL/D1 упоминаний: 40; SQL-файлов: 0; test-base.js:720: возможная интерполяция в SQL — "SELECT " +; test-base.js:954: возможная интерполяция в SQL — "SELECT COUNT(*) AS users, " +; test-base.js:975: возможная интерполяция в SQL — "SELECT COALESCE(SUM(amount), 0) AS income_today " +; test-base.js:1283: возможная интерполяция в SQL — await _mig("UPDATE creators SET userId = ? WHERE userId = ?", `LOGS_${newId}`, `; test-base.js:1341: возможная интерполяция в SQL — const sql = "UPDATE creators SET data = json_set(data, '$.bots', json((SELECT js; ai/agents/data/analytics-engineer-agent.md: правило параметризации SQL
