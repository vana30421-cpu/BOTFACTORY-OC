# T-005 — Казино #28: бонусы, настройки, язык/валюта/режим ставок (DuckyDice 1:1)

- Срок: 23.12.2026 22:15 МСК
- Причина: Егор снял живьём @DuckyDiceBot (Telegram Web) — экраны бонусов, настроек, профиля; нужен перенос в казино #28 BotFACTORY Creator (staging creatorbot-test) 1 в 1 по структуре, текстам и порядку кнопок. Казино на виртуальных очках: деньги DuckyDice → очки, без выводов/пополнений/комиссий.

## Подзадачи
1. Раздел «🎁 Бонусы» (cas_bonus) + кнопки входа в главное меню и профиль; порядок кнопок как у DuckyDice.
2. Подэкраны: Бонус за ранг + Список рангов; VIP статус + Список VIP уровней; Недельный бонус (cas_weekly); Рейкбек; Reload; Опубликовать историю; Задания (ежедневные/еженедельные); Получить монетки; Lucky Wheel → cas_wheel; Активировать промокод → cas_promo.
3. Настройки (cas_settings): Язык, Валюта, Значки, Приватный аккаунт (✅), Режим ставок, Колесо удачи: уведомления, Баланс монеток, Назад — по одной в ряд; экраны Язык (12 языков), Валюта (17 валют), Режим ставок (Быстрая | Обычная).
4. Правила #28 не ломать; cas_top, cas_owners, cas_admin, «Управление ботом», «Мои боты», «Заработок», ПДн, Flowly не трогать.
5. Проверки: node --check; casino.test; casino-main-screen-callbacks; casino-start-worker; casino-callback-worker; ui.test; screens.test; button_audit.
6. Коммит и push в main botfactory. Staging deploy и живые нажатия в Telegram Web — проверяет Buffy.

## План проверки
- node --check creatorbot_topup_fixed.js
- tests/casino.test.cjs (30/30), casino-main-screen-callbacks, casino-start-worker, casino-callback-worker
- tests/creator2/ui.test.cjs (185/0), screens.test.cjs (26/0)
- tests/creator2/button_audit.test.cjs: 16 pre-existing unhandled, новых callback нет
- Staging: creatorbot-test, VERSION 2026-12-23-2135; живые нажатия в @trtrtrtrtt6666777bot — Buffy

## Статус
DONE (код + тесты + push); staging deploy и live QA — за Buffy.
