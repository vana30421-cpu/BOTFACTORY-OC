# Проверка перед сдачей задания (day) — staging

Дата: 2026-12-18. База: `botfactory` main (day weekly report). Staging: `creatorbot-test`.

## Изменено

1. **Предпроверка перед отправкой отчёта** (`creatorbot_topup_fixed.js` ~34010)
   - При нажатии «📤 Отправить отчёт» проверяются доступные условия: задание активно, лимит не исчерпан, отчёт ещё не отправлялся, ссылка корректна.
   - При ошибке — точная причина + кнопка «🔧 Исправить и отправить снова».
   - При успехе — чек-лист проверенного + список того, что проверит сервис (подписка, срок, канал/ссылка).
2. **Предпроверка перед сохранением** (~36030)
   - Повторная проверка при получении доказательств; при ошибке отчёт не сохраняется, показывается причина и кнопка повтора.

## Проверки

- `node --check creatorbot_topup_fixed.js` — PASS.
- `tests/creator2/ui.test.cjs` — 91 pass / 0 fail.
- `tests/mgram-partner-sync.test.cjs` — PASS.
- Staging deploy: Worker `creatorbot-test`, Version ID `9d33f14b-1de3-4225-8c3d-1341b60f8c96`, D1 `botfactory-test-db`.
- Smoke GET `/` → HTTP 200 "Worker Alive".

## Не трогалось

- Прод `creatorbot` и его D1/секреты.
- `botfactory` (пуш делает пользователь).
- Рабочие MGRAM/Trafsly/PiarFlow.
