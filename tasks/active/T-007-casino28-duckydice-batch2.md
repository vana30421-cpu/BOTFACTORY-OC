# T-007 — Казино #28: DuckyDice 1:1, батч 2

- Владелец: Егор. Поставлено: 23.12.2026, срок: 24.12.2026 20:00 МСК.
- Статус: DONE (код + тесты + push в main botfactory, commit 6d076fb). Staging deploy и live QA — Buffy.

## Объём
«Играть» → «Оригиналы» (20 игр по 2 в ряд), экраны ставки DuckyDice (10 21 41 103 207; Lucky Row 100 103 207; «Реальный баланс»; «Назад»), Hilo по screens.jsonl, Монетка x2; «Реальный баланс» (Недостаточно средств для игры, $0.00, [Монетки][Пополнение]); «Бонусы» (кнопки по одной в ряд, URL Lucky Wheel и промокода); Рейкбек и Reload дословно; «Ежедневный розыгрыш» дословно; «Статистика» рефералов с 7/14/31 дней; ссылки RaikaGames/RaikaGameChat/DD_Alerts/RaikaGameSupport/FAQ.

## Не было в screens.jsonl
«Бонус за ранг», «VIP статус», «Недельный бонус», «Задания», «Задания за неделю», «Монетки», «Опубликовать историю», все подэкраны «Настроек» — остались из батча 1 (58639fe). Егор снимет отдельно.

## Проверки
node --check PASS; casino.test 32/32; casino-main-screen-callbacks PASS; casino-start-worker PASS; casino-callback-worker PASS; ui.test 185/0; screens.test 26/0; button_audit 16 pre-existing.

## Осталось
Staging deploy creatorbot-test (VERSION 2026-12-23-2335) и живые нажатия — Buffy.

## Дополнение 23.12 20:57 (batches follow-up)
- Егор прислал точные тексты экранов, которых не было в screens.jsonl. Выровнены 1 в 1: «Бонусы», «Бонус за ранг» (Без ранга / Железо I, 100 очков, 10 000 очков, доступ к рейкбеку), «VIP статус» (Без VIP, Преимуществ пока нет., 500 000 очков), «Недельный бонус», «Задания» (Ежедневные задания, Завершение: in N hours, Квест 1 с фри-игрой в Русская рулетка, Прогресс: 0 / 1, вкладки Ежедневные/Еженедельные/Назад).
- Ранги и VIP-тиры переведены в очки: Железо I = 10000, _ddRankIdx = -1 для «Без ранга»; VIP 0 / 500000 / 1500000 / 5000000 / 10000000 / 25000000.
- Коммит в main botfactory: db14f8c (6d076fb..db14f8c). Тесты: node --check PASS, casino.test 33/33, casino-main-screen-callbacks 54 PASS, casino-start-worker PASS, casino-callback-worker PASS.
- Ожидается: экраны «Монетки» и подэкраны «Настроек» (Егор пришлёт отдельно). Staging deploy (VERSION 2026-12-23-2355) — Егор/Buffy.
