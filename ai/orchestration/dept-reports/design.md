# Отчёт департамента design

- Время (МСК): 2026-12-21 17:27
- Ролей в департаменте: 10
- Задач в очереди: 0
- Проверено файлов: 107
- Проверено строк: 72282
- Найдено: 96
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Design: 107 файлов, 72282 строк, находок 96.

## Находки (файл:строка)
- PNG упоминаний: 4
- creatorbot_topup_fixed.js:6348: PNG widget fallback — const pngMatch = getPath.match(/^\/widget\/(\d+)\.png$/);
- tools/widget-wm-check.cjs:5: PNG widget fallback — const r = await fetch(`${BASE}/widget/28.png`);
- ASCII/emoji таблиц: 80
- Много ASCII-таблиц: 80
- ai/agents/design/ux-research-agent.md: запрет PNG fallback
- creatorbot_topup_fixed.js:535: длинная подпись кнопки — { type: "paragraph", text: "Основной — оплата ботов и хостинга. Партнёрский — рефералы + з
- creatorbot_topup_fixed.js:599: длинная подпись кнопки — { type: "paragraph", text: "VIP действует на выбранного бота. Продление добавляет срок к т
- creatorbot_topup_fixed.js:3655: длинная подпись кнопки — { type: "heading", size: 1, text: "🎄 Запустите собственного Telegram-бота" },
- creatorbot_topup_fixed.js:3656: длинная подпись кнопки — { type: "paragraph", text: "Не нужно разрабатывать всё с нуля. Выберите готовую основу, из
- creatorbot_topup_fixed.js:3687: длинная подпись кнопки — { type: "paragraph", text: "2. Изучите описание, пример и стоимость." },
- creatorbot_topup_fixed.js:3688: длинная подпись кнопки — { type: "paragraph", text: "3. Нажмите «Купить», только если решение вам подходит." },
- creatorbot_topup_fixed.js:3689: длинная подпись кнопки — { type: "paragraph", text: "4. Подключите своего бота через BotFather." }
- creatorbot_topup_fixed.js:3707: длинная подпись кнопки — { type: "paragraph", text: "Выберите формат проекта. Следующим шагом вы опишете задачу." }
- creatorbot_topup_fixed.js:396: пустая подпись или пустой текст — } catch (e) { return { text: "", vip: !!vipActive, limits: {}, freeLimits: {}, vipLimits: 
- creatorbot_topup_fixed.js:635: пустая подпись или пустой текст — if (!["creator", "bots", "all", "specific"].includes(mode)) return { active: false, text: 
- creatorbot_topup_fixed.js:639: пустая подпись или пустой текст — if ((hasStart && (!Number.isFinite(start) || now < start)) || (hasEnd && (!Number.isFinite
- creatorbot_topup_fixed.js:642: пустая подпись или пустой текст — if (!Number.isInteger(from) || !Number.isInteger(to) || from < 0 || from > 1439 || to < 0 
- creatorbot_topup_fixed.js:644: пустая подпись или пустой текст — if (!(from <= to ? mins >= from && mins <= to : mins >= from || mins <= to)) return { acti
- creatorbot_topup_fixed.js:648: пустая подпись или пустой текст — if (!applies) return { active: false, text: "" };
- creatorbot_topup_fixed.js:659: пустая подпись или пустой текст — } catch (e) { return { active: false, text: "" }; }
- creatorbot_topup_fixed.js:3595: пустая подпись или пустой текст — feedback: { text: "" },
- creatorbot_topup_fixed.js: повторы подписей кнопок (800 шт.)

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. PNG упоминаний: 4; creatorbot_topup_fixed.js:6348: PNG widget fallback — const pngMatch = getPath.match(/^\/widget\/(\d+)\.png$/);; tools/widget-wm-check.cjs:5: PNG widget fallback — const r = await fetch(`${BASE}/widget/28.png`);; ASCII/emoji таблиц: 80; Много ASCII-таблиц: 80; ai/agents/design/ux-research-agent.md: запрет PNG fallback; creatorbot_topup_fixed.js:535: длинная подпись кнопки — { type: "paragraph", text: "Основной — оплата ботов и хостинга. Партнёрский — рефералы + з; creatorbot_topup_fixed.js:599: длинная подпись кнопки — { type: "paragraph", text: "VIP действует на выбранного бота. Продление добавляет срок к т; creatorbot_topup_fixed.js:3655: длинная подпись кнопки — { type: "heading", size: 1, text: "🎄 Запустите собственного Telegram-бота" },; creatorbot_topup_fixed.js:3656: длинная подпись кнопки — { type: "paragraph", text: "Не нужно разрабатывать всё с нуля. Выберите готовую основу, из; creatorbot_topup_fixed.js:3687: длинная подпись кнопки — { type: "paragraph", text: "2. Изучите описание, пример и стоимость." },; creatorbot_topup_fixed.js:3688: длинная подпись кнопки — { type: "paragraph", text: "3. Нажмите «Купить», только если решение вам подходит." },; creatorbot_topup_fixed.js:3689: длинная подпись кнопки — { type: "paragraph", text: "4. Подключите своего бота через BotFather." }; creatorbot_topup_fixed.js:3707: длинная подпись кнопки — { type: "paragraph", text: "Выберите формат проекта. Следующим шагом вы опишете задачу." }; creatorbot_topup_fixed.js:396: пустая подпись или пустой текст — } catch (e) { return { text: "", vip: !!vipActive, limits: {}, freeLimits: {}, vipLimits: ; creatorbot_topup_fixed.js:635: пустая подпись или пустой текст — if (!["creator", "bots", "all", "specific"].includes(mode)) return { active: false, text: ; creatorbot_topup_fixed.js:639: пустая подпись или пустой текст — if ((hasStart && (!Number.isFinite(start) || now < start)) || (hasEnd && (!Number.isFinite; creatorbot_topup_fixed.js:642: пустая подпись или пустой текст — if (!Number.isInteger(from) || !Number.isInteger(to) || from < 0 || from > 1439 || to < 0 ; creatorbot_topup_fixed.js:644: пустая подпись или пустой текст — if (!(from <= to ? mins >= from && mins <= to : mins >= from || mins <= to)) return { acti; creatorbot_topup_fixed.js:648: пустая подпись или пустой текст — if (!applies) return { active: false, text: "" };; creatorbot_topup_fixed.js:659: пустая подпись или пустой текст — } catch (e) { return { active: false, text: "" }; }; creatorbot_topup_fixed.js:3595: пустая подпись или пустой текст — feedback: { text: "" },; creatorbot_topup_fixed.js: повторы подписей кнопок (800 шт.)
