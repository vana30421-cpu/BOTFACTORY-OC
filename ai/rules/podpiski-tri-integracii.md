# Подписки через @TestCreatorBotf_bot: Flowly, FlowLinks, NeoAds (24.12.2026)

Три разных сервиса, не путать:
- Flowly — @motiv_app (мини-апп), заявка вручную через Егора.
- FlowLinks — @FlowLinks_Bot, через фабрику ботов, API https://flowlinksapi.org/docs.
- NeoAds — @NeoAdsAgent, заявка вручную через Егора.
Все три: в «Заработать» и в «Доп. заработок» как ОП-подписки.

Порядок:
1. web.telegram.org/k/?account=1#@TestCreatorBotf_bot → reload → ждать 8 с → спрятать .chat-input.
2. «Заработать» → «Подписки» → сервис или «Все подписки» (по убыванию награды).
3. «Взять» (лимит 10 в день).
4. «Открыть задание». Ссылки:
   - https://t.me/+КОД — открыть web.telegram.org/k/?account=1#?tgaddr=<encodeURIComponent('tg://join?invite=КОД')>, ждать 8 с, нажать JOIN («Leave» = подписка есть).
   - https://t.me/бот?start=... — открыть бота, нажать Start.
   - https://t.me/motiv_app/app?startapp=... — мини-апп, в Telegram Web не открывается, такие задания оставить.
5. Вернуться в бота, снова открыть список, нажать «Проверить выполнение». Успех: «Задание подтверждено», заморозка 24 ч.
6. Держать канал 72 ч, потом «Я отписался». Запись в telegram/botfactory_subs.json.

Проверено 24.12: Взаимные Рефералы Подписки Реакции 0,80 ₽ — подтверждено; Brawl Stars Datamines | BSD 0,90 ₽ — подтверждено.

FlowLinks API (X-API-Key: FLOWLINKS_API_KEY, не в коде):
- POST https://flowlinksapi.org/api/v1/offer {"user_id":123} → offers
- POST https://flowlinksapi.org/api/v1/check {"offer_id":1,"user_id":123} → OK, NOT_OK, INACTIVE, OtherOffer, FAKE

Вебхуки: фабрика — юзернейм и id пользователя, канал и ссылка, юзернейм бота, подпись HMAC-SHA256 в X-Signature; «Заработать» — подписки и отписки, на отписке снимать награду; адреса задаются отдельно.
