# Creator 2.0 — единственная база BotFACTORY Creator

Правило Егора (18.12.2026): Creator 2.0 заносится в основную ветку main репозитория vana30421-cpu/botfactory и используется как единственная база. Старые базы (без creator2:ui) не деплоятся.

## Что такое Creator 2.0
- Источник: ветка fix/creator-earn-20261217 (коммит 1451da8 на 18.12.2026), файл creatorbot_topup_fixed.js, шапка «// <creator2:ui> Creator 2.0 — Design System + Rich Text Engine».
- Признаки: tg-button, rich_message, sendRichMessage, таблицы «Баланс» («Счёт / Сумма»), цветные кнопки, rich-карточки («Привлеките внимание к своему проекту»).
- main обязан содержать creator2:ui. Если в main нет creator2:ui — база неверная, деплой запрещён.

## Как работаем
1. Все правки и новые функции делаются только поверх Creator 2.0 в main.
2. Новые функции из других веток переносятся в Creator 2.0, а не наоборот.
3. Не переносить в Creator 2.0 глобальное вырезание эмодзи и фильтрацию кнопок: они портят rich-дизайн и ломают нажатия.
4. Перед деплоем на staging creatorbot-test проверить: в коде есть creator2:ui, tg-button, rich_message; тесты проходят; обязательные реальные нажатия в тест-креаторе @TestCreatorBotf_bot.
5. После каждого деплоя в отчёте: версия staging, проверка нажатий, что перенесено.

## Связанные правила
- ai/orchestration/fon-15min.md — 15-минутный фон и отчёты.
- plans/creator-improvements.md и plans/global-redesign.md в чате Buffy.
