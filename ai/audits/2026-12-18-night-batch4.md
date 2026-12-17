# Ночной аудит Creator — Batch 4

Дата: 2026-12-18. База: `botfactory` main (batch 3 sync). Staging: `creatorbot-test`.

## Исправлено (4)

1. **Безопасность: валидация `workerName` в `checkAndRestoreDBBinding`** (`creatorbot_topup_fixed.js` ~48482)
   - Имя воркера из конфига могло содержать путь/спецсимволы и влиять на URL Cloudflare API.
   - Добавлена проверка по шаблону `^[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}$`.
   - Отдел: админка/безопасность. Приоритет: P2.

2. **Админка: защита `CREATOR_CONFIG.ADMIN_IDS` от undefined** (~38903, `showAdminsPanel`)
   - `forEach` на undefined падал.
   - Добавлена проверка массива.
   - Отдел: админка. Приоритет: P3.

3. **Админка: валидация ID при снятии маркетолога** (~13748)
   - Нечисловой ID теперь отклоняется.
   - Отдел: админка. Приоритет: P3.

4. **Вывод средств: сравнение баланса резерва через Number** (~5267, `retryFailedWithdrawals`)
   - Строковое сравнение могло давать неверный результат.
   - Приведение к Number.
   - Отдел: платежи/вывод. Приоритет: P2.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `2a708fc5-59d9-4178-8a37-a8fd247a47da`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).

## Осталось

- Глубже проверить рассылки, создание/управление ботами, вебхуки и безопасность (batch 5).
- Повторить прогон после применения патча пользователем.
