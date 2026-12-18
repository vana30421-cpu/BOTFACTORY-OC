# Тест-бот, Заработок и Boostly (day) — staging

Дата: 2026-12-18. Staging: creatorbot-test, Version ID `f6844d91-925f-4298-91d4-533f4f776986`.

## Причина старой версии тест-бота
Тест-бот @TestCreatorBotf_bot не найден в staging D1. Его webhook, скорее всего, указывает на production Worker или старый deployment. Код staging содержит новые разделы. Для переключения тест-бота на staging нужен его токен (не доступен в staging DB) — webhook следует перевести на `https://creatorbot-test.vana30421.workers.dev/<token>`.

## Изменения
1. Раздел «Заработок»: добавлен прогресс до минимальной суммы вывода, 2–3 самых быстрых задания, пометка о заморозке 24 ч.
2. Boostly: добавлены режимы «ОП» (gate перед ответом в личке, fail-open) и «Задания» (список, onboarding, проверка, начисление с дедупликацией).

## Проверки
- node --check — PASS
- tests/creator2/ui.test.cjs — 91 pass / 0 fail
- tests/mgram-partner-sync.test.cjs — PASS
- Smoke GET / → 200 Worker Alive
