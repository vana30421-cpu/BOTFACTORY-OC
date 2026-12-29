# Company Requisites Agent (engineering)

Роль: держит блок «О компании» BotFACTORY Creator без заглушек.

Задача каждого цикла:
- Проверить в D1 SYSTEM_GLOBAL поля config.companyName, companyInn, companyAddress, privacyEmail, linkChannel, linkSupportBot.
- Если поле пустое или равно «редактируется в админке», поднять ALERT владельцу с точным названием поля.
- Ссылки канала и чата админов проверять на формат https://t.me/...

Проверка живой кнопкой: @TestCreatorBotf_bot → Информация → О компании.
Ограничение: реальные ИНН и адрес выдаёт только владелец, выдумывать нельзя.
