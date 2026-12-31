# Память перед циклом (2026-12-31T17:57:47Z)

Правил: 5, фактов: 103

## Последние правила
- Правило: в тихие часы цикл обязан реально выполнить шаг (gw-runner, живая проверка бота, D1, деплой, задача kanopy) и только потом молчать. Пустой цикл — нарушение.
- аудит текстов и кнопок: старые строки, запрещённые слова, дубли кнопок.
- Память: перед каждым запросом и ответом Buffy обязана открыть ai/memory/store.json, сделать search по теме и brief по правилам; раз в 15 минут память обновляется через tools/ai_memory.py sync.
- Память: каждое правило с словами «не трогать», «нельзя», «запрещено» из памяти обязательно к исполнению; GitHub Actions читает её и проверяет каждые 15 минут.
- Никогда не трогать канал @BotFactoryCRnew и прод без разрешения Founder; деньги и секреты только через Founder.

## Последние факты
- 2026-12-31 00:45: VELTRIX готов к финалу по тестам (575/575, check 24 файла), правка handleBuy: внутренняя ошибка больше не видна пользователю, коммит 00d8eb6. Ждут решения Founder: секреты BOT_TOKEN/H1CLOUD_API_TOKEN/PA
- 2026-12-31 08:18 МСК: цикл оркестратора — канбан Сделать 426, В работе 102, Готово 568; тест /health ok 2026-12-31-0705, прод /health ok но имя воркера чужое; второй поток не запущен, бесплатная модель занята (sessions_i
- 2026-12-31 08:20 МСК: selfcheck теста зелёный 958/958 по ?key=; workflow staging-selfcheck строгий (403 = красный), коммит e45ab48f2; прод /selfcheck 403 (другой ключ, зона Егора).
- 2026-12-31: экран «Доступ откроется после подписки» — это текст Boostly OP-гейта (поле text из https://www.boostlyofficial.online/v1/gate), не наш текст. Искать его в коде бесполезно. На тесте гейт выключен (creatorbot_t
- 2026-12-31: не доверять «зелёным» прогонам, которые ничего не делают. Оркестратор департаментов 5 дней показывал success, а kanopy не двигался: CLI искался по несуществующему пути и в workflow не было переменных доступов
- FAIL Workforce activity watch (15 min) #9 (2026-12-31T14:22:41Z, https://github.com/vana30421-cpu/BOTFACTORY-OC/actions/runs/52980984228)
- FAIL Pre-deploy live gate (15 min) #86 (2026-12-31T13:56:18Z, https://github.com/vana30421-cpu/BOTFACTORY-OC/actions/runs/52977116986)
- FAIL Pre-deploy live gate (15 min) #85 (2026-12-31T13:56:17Z, https://github.com/vana30421-cpu/BOTFACTORY-OC/actions/runs/52977114429)
- FAIL Actions verify all tasks (5 min) #6 (2026-12-31T12:30:23Z, https://github.com/vana30421-cpu/BOTFACTORY-OC/actions/runs/52964931266)
- FAIL .github/workflows/new-tasks-watch-5min.yml #1 (2026-12-31T15:26:42Z, https://github.com/vana30421-cpu/BOTFACTORY-OC/actions/runs/52990462378)
