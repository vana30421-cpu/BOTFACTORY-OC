
## 2026-12-21 — Creator 24/7 verification (автоматическая проверка)
- Создан скрипт `tools/creator-24-7-verify.cjs` и workflow `creator-24-7-verification-15min.yml` (каждые 15 минут).
- Проверки: node --check PASS, тесты Creator 2.0 (ui 158/0, empty-data 6/0, live-press 17/0, full-walk 7/0, block17-45 12/0), audit-callbacks 0 dead, дизайн earn screens clean, security scan 0 issues, button-smoke пропущен (нет env в локальном прогоне).
- Документы/легальность: ссылки-заглушки `https://telegra.ph/offer`, `/privacy`, `/user_agreement`, `/personal_data` возвращают 404. Это P1: заменить на реальные опубликованные тексты или убрать из бота. Также конфиги содержат `t.me/your_*` заглушки.
- Строка отчёта: `ai/memory/deploys/2026-12-21.md`.

## 2026-12-21 08:40 — оценки (ratings) не подтверждены живьём
- Симптом: /selfcheck/message-path отдаёт rating_path FAIL, count=0, хотя шаг «handleCreatorBot called» проходит без исключения.
- Проверено мной: таблица ratings в staging создана правильно, прямой INSERT через /selfcheck/write даёт PASS. Значит база и права в порядке, дело в ветке обработчика.
- Ветка `cr_rate_kb_up` есть (строка ~24192), INSERT INTO ratings внутри неё есть, ошибка глотается `catch (e) {}`.
- Вывод: нужно убрать пустой catch и логировать ошибку, иначе причину не видно. Тест-эндпоинт обрывается раньше, чем доходит до оценки.
- Статус: не закрыто. Экран «Средняя оценка» на staging считать непроверенным.
- 08:42, уточнение: эндпоинт /selfcheck/message-path падает внутри себя — "Cannot read properties of undefined (reading 'push')" в шаге rating path. Это баг проверки, не продукта. Ветка оценки в боте при этом не подтверждена и не опровергнута. Проверять оценку надо живым нажатием в @TestCreatorBotf_bot.

- 12:15: минимум вывода встречается в 3 местах (карточка, кнопка «Вывести», текст подтверждения); сверить единый источник settings.min_withdraw — на проверке Reward-Minute Auditor.
