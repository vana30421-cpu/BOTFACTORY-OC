# Сначала вебхук, потом кнопки (26.12.2026)

Порядок проверки, когда кнопки в боте не отвечают. Не начинать с кода.

1. `GET /health`: сверить `webhookUrl`, `allowedUpdates`, `pendingUpdateCount`, `lastCallbackAt`.
   - `webhookUrl` должен быть `https://<worker>/webhook`, не корень.
   - `allowedUpdates` должен содержать `callback_query` и `widget_query`.
2. Если не так — вызвать `GET /admin/fix-webhook?key=<SELFCHECK_KEY>` (staging creatorbot-test) и проверить `/health` ещё раз. Одна минута вместо десяти.
3. Потом смотреть таблицу `creatorbot_button_events`: есть ли запись с реальным `user_id`. Нет записи — сервер нажатие не получал, код не виноват.
4. И только после этого читать обработчик.

Ловушки, на которых уже потеряли время:
- `checkCreatorWebhook` без `env.WORKER_URL` молча не срабатывает — переменная `WORKER_URL` обязана быть в `wrangler.staging.toml`.
- Ключ `SELFCHECK_KEY` в `secrets/selfcheck.key` лежит без имени, только значение.
- Если в Telegram Web нажатие не даёт даже спиннера на кнопке, подозревать саму вкладку браузера, а не бота: проверить, что `/start` в той же сессии доходит (он доходит), и нажать кнопку заново после перезагрузки.
