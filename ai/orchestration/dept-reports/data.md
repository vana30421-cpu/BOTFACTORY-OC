# Отчёт департамента data

- Время (МСК): 2026-12-21 15:42
- Ролей в департаменте: 4
- Задач в очереди: 0
- Проверено файлов: 107
- Проверено строк: 72209
- Найдено: 4
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Data: 107 файлов, 72209 строк, находок 4.

## Находки (файл:строка)
- SQL/D1 упоминаний: 40
- SQL-файлов: 1
- creatorbot_topup_fixed.js:841: возможная интерполяция в SQL — "SELECT " +
- creatorbot_topup_fixed.js:1199: возможная интерполяция в SQL — "SELECT COUNT(*) AS users, " +
- creatorbot_topup_fixed.js:1220: возможная интерполяция в SQL — "SELECT COALESCE(SUM(amount), 0) AS income_today " +
- creatorbot_topup_fixed.js:1784: возможная интерполяция в SQL — await _mig("UPDATE creators SET userId = ? WHERE userId = ?", `LOGS_${newId}`, `
- ai/agents/data/analytics-engineer-agent.md: правило параметризации SQL

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. SQL/D1 упоминаний: 40; SQL-файлов: 1; creatorbot_topup_fixed.js:841: возможная интерполяция в SQL — "SELECT " +; creatorbot_topup_fixed.js:1199: возможная интерполяция в SQL — "SELECT COUNT(*) AS users, " +; creatorbot_topup_fixed.js:1220: возможная интерполяция в SQL — "SELECT COALESCE(SUM(amount), 0) AS income_today " +; creatorbot_topup_fixed.js:1784: возможная интерполяция в SQL — await _mig("UPDATE creators SET userId = ? WHERE userId = ?", `LOGS_${newId}`, `; ai/agents/data/analytics-engineer-agent.md: правило параметризации SQL
