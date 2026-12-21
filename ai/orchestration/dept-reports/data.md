# Отчёт департамента data

- Время (МСК): 2026-12-21 15:45
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 106
- Проверено строк: 72187
- Найдено: 8
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Data: 106 файлов, 72187 строк, находок 8.

## Находки (файл:строка)
- SQL/D1 упоминаний: 160
- SQL-файлов: 1
- creatorbot_topup_fixed.js:841: возможная интерполяция в SQL — "SELECT " +
- creatorbot_topup_fixed.js:1199: возможная интерполяция в SQL — "SELECT COUNT(*) AS users, " +
- creatorbot_topup_fixed.js:1220: возможная интерполяция в SQL — "SELECT COALESCE(SUM(amount), 0) AS income_today " +
- creatorbot_topup_fixed.js:1784: возможная интерполяция в SQL — await _mig("UPDATE creators SET userId = ? WHERE userId = ?", `LOGS_${newId}`, `
- creatorbot_topup_fixed.js:1844: возможная интерполяция в SQL — const sql = "UPDATE creators SET data = json_set(data, '$.bots', json((SELECT js
- ai/agents/data/analytics-engineer-agent.md: правило параметризации SQL

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. SQL/D1 упоминаний: 160; SQL-файлов: 1; creatorbot_topup_fixed.js:841: возможная интерполяция в SQL — "SELECT " +; creatorbot_topup_fixed.js:1199: возможная интерполяция в SQL — "SELECT COUNT(*) AS users, " +; creatorbot_topup_fixed.js:1220: возможная интерполяция в SQL — "SELECT COALESCE(SUM(amount), 0) AS income_today " +; creatorbot_topup_fixed.js:1784: возможная интерполяция в SQL — await _mig("UPDATE creators SET userId = ? WHERE userId = ?", `LOGS_${newId}`, `; creatorbot_topup_fixed.js:1844: возможная интерполяция в SQL — const sql = "UPDATE creators SET data = json_set(data, '$.bots', json((SELECT js; ai/agents/data/analytics-engineer-agent.md: правило параметризации SQL
