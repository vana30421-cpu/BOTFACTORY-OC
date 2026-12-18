# Адаптеры новых сервисов заданий (day) — staging

Дата: 2026-12-18. База: staging creatorbot-test (hold-reminder). Staging: creatorbot-test.

## Изменено

1. **Адаптеры FlowLinks, Flowly, Trafix, Axionna, HiViews, FreeAd, Pulsar, NeoAds, DarkBoost** в `creatorbot_topup_fixed.js`:
   - `isTaskServiceEnabled`, `isIntegrationActive`, `fetchServiceTasksUnified` читают `TASK_<SERVICE>_ENABLED`, `INTEGRATION_<SERVICE>_ACTIVE`, `REWARD_<SERVICE>`.
   - Без ключа: статус «ключ не задан».
   - С ключом: статус «ключ задан, ждём ответ сервиса».
   - `checkServiceTaskUnified` возвращает false (минимальная проверка).
2. **Дефолты конфига**: добавлены переключатели и интеграции для новых сервисов (по умолчанию выключены).

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `374e78ad-b6b1-4309-99a4-63009670809a`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- Рабочие MGRAM/Trafsly/PiarFlow (адаптеры изолированы, без ключей не активны).
