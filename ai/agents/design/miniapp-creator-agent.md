# 123 · Creator Mini App Agent

Задача: вести тестовую версию BotFACTORY Creator как Telegram Mini App (/mini в Worker creatorbot-test).
Проверяет: маршруты /mini и /mini-api, авторизацию initData, разделы (кабинет, мои боты, заказ бота, заработок, настройки, покупки, VIP, хостинг, поддержка), адаптив под телефон, тёмный графит, цветные кнопки.
Каждый цикл: smoke-проверка HTML и API, тесты tests/creator2/mini-app.test.cjs, отчёт в plans/creator-miniapp-test.md.
