# Ночной аудит Creator — Batch 2

Дата: 2026-12-18. База: `botfactory` main `1d9071a` (свежий raw). Staging: `creatorbot-test`.

## Исправлено (4)

1. **DarkBoost cron безопасно включён** (`creatorbot_topup_fixed.js` ~50716, `cronDarkboostSync`)
   - Раньше функция начиналась с `return;` — крон полностью отключён.
   - Теперь выполняется только если в `managed_bots` есть хотя бы один включённый бот с непустым `DARKBOOST_API_KEY`; внутри цикла боты без ключа пропускаются.
   - Отдел: ОП/доп. заработок (DarkBoost). Приоритет: P2.

2. **Дублирующий ключ `username` в объекте нового пользователя** (~40511)
   - Второй `username` перезаписывал первый значением `""`, теряя `hidden`.
   - Объединён в один ключ с цепочкой фолбэков до `hidden`.
   - Отдел: onboarding/пользователи. Приоритет: P3.

3. **xRocket webhook: replay-protection для 10-секундных timestamp** (~892, `_verifyXrocketWebhookSignature`)
   - Timestamp длиной 10 цифр (секунды) сравнивался с `now` в миллисекундах, что всегда давало разницу >5 мин и отклоняло подпись.
   - Конвертация секунд → миллисекунды при длине 10.
   - Отдел: платежи/xRocket. Приоритет: P1.

4. **DarkBoost: защита от запуска без ключа** (в рамках п.1).

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `274e0c2e-1e30-4efb-aa1e-ed81bda2d313`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).

## Осталось

- Проверить админку/выводы/рассылки/создание ботов/вебхуки глубже (batch 3).
- Повторить прогон после применения патча пользователем.
