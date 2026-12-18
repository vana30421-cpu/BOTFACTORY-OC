# Еженедельный отчёт креатору (day) — staging

Дата: 2026-12-18. База: `botfactory` main (day smart-pick). Staging: `creatorbot-test`.

## Изменено

1. **Кнопка «📊 Отчёт за неделю» в меню «Заработок»** (`creatorbot_topup_fixed.js` ~33311)
   - Добавлена кнопка с callback `pr_earn_weekly` рядом с «🎯 Умный подбор».
2. **Обработчик `pr_earn_weekly`** (~36608)
   - Собирает отчёты за последние 7 дней из `extended_reports` по `userId`/`botId` (статусы approved/rejected/pending).
   - Считает общий доход через `extended_tasks.reward` (join в JS), топ-3 задания по доходу.
   - Показывает заработок за 7 дней, число выполненных/отклонённых, топ-3, 2 следующих шага к выплате.
   - Пустое состояние: при отсутствии отчётов/одобренных — понятное сообщение + кнопки «Задания»/«Назад».
   - Алиасы callback: `pr_weekly_report`, `pr_earn_report`.
   - Отдел: Заработок/UX. Приоритет: P2.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `71c5d8da-f221-4154-bf34-73d7e97e59e1`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).
- Рабочие MGRAM/Trafsly/PiarFlow.
- Старый список заданий остаётся доступным.
