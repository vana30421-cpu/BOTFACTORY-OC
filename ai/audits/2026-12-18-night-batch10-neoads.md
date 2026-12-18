# Ночной аудит Creator — Batch 10 (NeoAds key consistency)

Дата: 2026-12-18. База: `botfactory` main (batch 9 sync). Staging: `creatorbot-test`.

## Изменено

1. **NeoAds ключи унифицированы** (`creatorbot_topup_fixed.js`):
   - `TASK_NEODS_ENABLED` → `TASK_NEOADS_ENABLED`.
   - `INTEGRATION_NEODS_ACTIVE` → `INTEGRATION_NEOADS_ACTIVE`.
   - `REWARD_NEODS` → `REWARD_NEOADS` (с fallback на старое имя `REWARD_NEODS`).
   - Обратная совместимость: `isTaskServiceEnabled` проверяет `TASK_NEODS_ENABLED` если новый ключ отсутствует; `isIntegrationActive` возвращает true при наличии старого `INTEGRATION_NEODS_ACTIVE`; `getServiceReward` использует `REWARD_NEOADS || REWARD_NEODS`.
   - Отдел: интеграции/конфиг. Приоритет: P2.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `0aafeb3c-6e5b-478b-8acc-78529966009a`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).
- Рабочие MGRAM/Trafsly/PiarFlow.

## Осталось

- Нет известных рассогласований ключей для других сервисов.
