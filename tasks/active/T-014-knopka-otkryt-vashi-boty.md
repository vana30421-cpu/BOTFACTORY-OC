# T-014 «Открыть» в «Ваши боты» на staging

- Срок окончания: 25.12.2026 02:10 МСК.
- Причина: список «Ваши боты» берёт ботов из таблицы managed_bots, а обработчик manage_<id> искал бота только в user.bots. Если бот был в базе, но не в JSON пользователя, кнопка «Открыть» выдавала «Бот не найден!».
- Решение: добавлен метод findOwnedBot: если бота нет в user.bots, он читается из managed_bots (проверка ownerId), добавляется в user.bots и сохраняется. Подключено в 4 местах: manage_/refresh_, widget_, analytics_, checklist_.
- Проверка: node --check ok; 53 теста без падений; deploy staging 2026-12-25-0200 (Version 5132c4e6); /health ok:true, db:ok; живьём в Telegram Web @TestCreatorBotf_bot: «Мои боты» → «Открыть» на всех 4 ботах (#5, #23, #27, #28) открывает панель, «Бот не найден» нет.
- Скриншот: shots/bot-27-open-0200.png (локально).
- Коммит botfactory: 794ab30.
