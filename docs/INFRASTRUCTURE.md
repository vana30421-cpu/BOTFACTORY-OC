# Где что лежит (карта BotFACTORY)

Обновлено: 2026-12-22.

## Код и репозитории (GitHub, аккаунт vana30421-cpu)
- `botfactory` — код BotFACTORY Creator, ветка `main`. Файл приложения `creatorbot_topup_fixed.js`. Деплой на stage: `botfactory-oc/tools/deploy-staging.sh`.
- `BOTFACTORY-OC` — «мозги» компании: роли (`ai/agents/executive/MAIN-20.md`), правила, журналы циклов (`ai/memory/cycles/`), журнал роста (`ai/memory/growth/`), плейбуки, инструменты проверок (`tools/`), планы (`plans/`, включая копию рабочих планов в `plans/from-buffy/`).
- `sura` — сайт Sura, GitHub Pages: https://vana30421-cpu.github.io/sura/. Собирается workflow `.github/workflows/pages.yml` из `parts/index.html.gz.b64.*`. После правки `index.html` обязателен `tools/rebuild-parts.sh` и подъём `sura-vNN` в `sw.js`.

## Рабочие среды
- Cloudflare Workers: прод `@BotFactory_Creator_Bot`, тест https://creatorbot-test.vana30421.workers.dev (health: `/health`, там версия и статус БД).
- Cloudflare D1: прод `botdata` (id 9918b7a9-f41a-4b25-b4ba-f47768e9d867), тест `botfactory-test-db` (id 8b4de76d-ec1b-4ec5-a953-9bf79a2cbe41).
- Telegram-боты: @BotFactory_Creator_Bot (прод), @TestCreatorBotf_bot (проверки), @helperkkk01bot (отчёты), @Exchange_BotFactoryBot, @imperia_tg_bot, казино #28.
- Канал @BotFactoryCRnew — не трогать без разрешения.

## Что живёт вне Buffy (работает само)
GitHub-репозитории, GitHub Pages, Cloudflare Workers и D1, Telegram-боты. Если Buffy или этот чат закроются, это продолжит работать.

## Что живёт только у Buffy
- Локальная папка: клоны репозиториев, `secrets/`, `backups/` (дампы D1), рабочие копии.
- Напоминания и циклы (каждые 15 минут, проверка баз, утренняя сводка, итог дня), утренние/вечерние отчёты.
- Личные заметки Buffy о проектах.

## Что сделать, чтобы всё пережило Buffy
1. Дампы D1 складывать в приватное хранилище (не в публичный репозиторий): `tools/db-backup.cjs` уже умеет снимать срез.
2. Циклы и проверки перенести в GitHub Actions по расписанию (часть уже есть).
3. Планы и журналы держать в `BOTFACTORY-OC` (сделано), секреты только в GitHub Secrets и Cloudflare.
