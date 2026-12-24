# T-012. Три интеграции в Заработок: Flowly, FlowLinks, NeoAds

Срок: 2026-12-24 17:00 МСК. Постановка: Егор, 24.12.2026 16:49.

## Что нужно
1. Все три интеграции есть в списке «Заработать» и работают в «Доп. заработок» как ОП-подписки.
2. Flowly (@motiv_app) и NeoAds (@NeoAdsAgent) — заявка на подключение вручную через Егора.
3. FlowLinks (@FlowLinks_Bot) — подключение через фабрику ботов, API https://flowlinksapi.org/docs, ключ fl_… в секретах воркера (не в коде).
   - POST /api/v1/offer {user_id} → массив offers
   - POST /api/v1/check {offer_id, user_id} → OK, NOT_OK, INACTIVE, OtherOffer, FAKE
4. Вебхуки FlowLinks Factory: POST о подписках и отписках, поля: юзернейм и id пользователя, канал и ссылка, юзернейм бота; подпись HMAC-SHA256 по ключу профиля в заголовке X-Signature.
5. Вебхуки «Заработать»: POST о подписках и об отписках; на отписке снимать награду. Адреса для фабрики и для «Заработать» задаются отдельно.

## Подзадачи
- [ ] до 16:55 — ключ FLOWLINKS_API_KEY в секретах воркера.
- [ ] до 17:00 — код: офферы и проверка FlowLinks, вебхуки, ручные заявки Flowly и NeoAds.
- [ ] до 17:00 — скилл «подписки через @TestCreatorBotf_bot» для трёх интеграций.
- [ ] до 17:00 — живая проверка на staging (сборка после деплоя).

## Проверка
Экран «Заработать»: все три в списке; «Доп. заработок»: все три как ОП-подписки; подписка на канале засчитывается, отписка снимает награду.

## Проверено 17:02
- Ключ FlowLinks рабочий: POST /api/v1/offer {"user_id":6824942826} → {"status":"NO_OFFERS","offers":[],"count":0}; /check → {"status":"ERROR","error":"offer_not_found"}.
- Документация: /offer принимает user_id (обяз.), language_code, is_premium, first_name, last_name, limit (1–10). Ответ: status OFFER / NO_OFFERS / FAKE, offer_id, link (мини-апп flowlinks), title, reward, currency, kind (chat/bot/boost), expires_in, text, массив offers.
- /check {offer_id, user_id}: OK, NOT_OK, INACTIVE, OtherOffer, FAKE, Cancel. Деньги начисляются один раз при первом OK.
- Бот должен быть добавлен в «Продать трафик → В ботах», одобрен и запущен (@TestCreatorBotf_bot уже одобрен).
