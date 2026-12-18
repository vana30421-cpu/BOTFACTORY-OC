# Напоминание за 2 часа до конца удержания подписки (day) — staging

Дата: 2026-12-18. База: `botfactory` main (day submit-check). Staging: `creatorbot-test`.

## Изменено

1. **Напоминание в `handlePRCron`** (`creatorbot_topup_fixed.js` ~5379)
   - Для активных подписок (`activeSubs` и `activeTaskSubs`) проверяется, что срок удержания заканчивается в ближайшие 2 часа.
   - Отправляется сообщение «⏳ Не отписывайся ещё 2 ч, задание скоро закроется» с кнопкой статуса задания.
   - Повтор не отправляется: флаг `holdReminded` на каждой подписке.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `27c27295-dcce-428e-a56a-7d78080d085d`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).
- Рабочие MGRAM/Trafsly/PiarFlow.
