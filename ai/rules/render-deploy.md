# Render: деплой и настройка без зависаний

- Сервис kanopy: https://kanopy.onrender.com (srv-dcmk2d4s728c73968e80), форк github.com/vana30421-cpu/kanopy.
- Логи и setup-ссылку брать с https://dashboard.render.com/web/<id>/logs через page.evaluate (innerText), не через locator.
- Playwright на форме Render: не кликать «Add variable» в цикле — форма перерисовывается и вызов виснет 60 с. Задавать env переменными окружения при создании или через bulk edit.
- Админ kanopy: POST /api/setup {username,password,token}; токен из логов. При старте с KANOPY_ADMIN_USER/KANOPY_ADMIN_PASSWORD/KANOPY_SETUP_KEY админ создаётся сам.
- Бесплатный Render стирает SQLite при перезапуске: до реальной работы подключить Postgres (KANOPY_DATABASE).
- Секреты kanopy: secrets/kanopy.env.
