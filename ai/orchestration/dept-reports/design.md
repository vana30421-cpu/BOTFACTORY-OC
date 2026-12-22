# Отчёт департамента design

- Время (МСК): 2026-12-22 06:32
- Ролей в департаменте: 10
- Задач в очереди: 0
- Проверено файлов: 109
- Проверено строк: 73473
- Найдено: 97
- Изменено файлов: 1
- Модель: no-model

## Итог цикла
Design: 109 файлов, 73473 строк, находок 97.

## Находки (файл:строка)
- PNG упоминаний: 5
- creatorbot_topup_fixed.js:6393: PNG widget fallback — const pngMatch = getPath.match(/^\/widget\/(\d+)\.png$/);
- creatorbot_topup_fixed.js:12113: PNG widget fallback — __photoForm.append("photo", new Blob([__photoBytes], { type: "image/png" }), "wi
- tools/widget-wm-check.cjs:5: PNG widget fallback — const r = await fetch(`${BASE}/widget/28.png`);
- ASCII/emoji таблиц: 80
- Много ASCII-таблиц: 80
- ai/agents/design/ux-research-agent.md: запрет PNG fallback
- creatorbot_topup_fixed.js:535: длинная подпись кнопки — { type: "paragraph", text: "Основной — оплата ботов и хостинга. Партнёрский — рефералы + з
- creatorbot_topup_fixed.js:590: длинная подпись кнопки — { type: "paragraph", text: "VIP действует на выбранного бота. Продление добавляет срок к т
- creatorbot_topup_fixed.js:3646: длинная подпись кнопки — { type: "heading", size: 1, text: "🎄 Запустите собственного Telegram-бота" },
- creatorbot_topup_fixed.js:3647: длинная подпись кнопки — { type: "paragraph", text: "Не нужно разрабатывать всё с нуля. Выберите готовую основу, из
- creatorbot_topup_fixed.js:3678: длинная подпись кнопки — { type: "paragraph", text: "2. Изучите описание, пример и стоимость." },
- creatorbot_topup_fixed.js:3679: длинная подпись кнопки — { type: "paragraph", text: "3. Нажмите «Купить», только если решение вам подходит." },
- creatorbot_topup_fixed.js:3680: длинная подпись кнопки — { type: "paragraph", text: "4. Подключите своего бота через BotFather." }
- creatorbot_topup_fixed.js:3698: длинная подпись кнопки — { type: "paragraph", text: "Выберите формат проекта. Следующим шагом вы опишете задачу." }
- creatorbot_topup_fixed.js:396: пустая подпись или пустой текст — } catch (e) { return { text: "", vip: !!vipActive, limits: {}, freeLimits: {}, vipLimits: 
- creatorbot_topup_fixed.js:626: пустая подпись или пустой текст — if (!["creator", "bots", "all", "specific"].includes(mode)) return { active: false, text: 
- creatorbot_topup_fixed.js:630: пустая подпись или пустой текст — if ((hasStart && (!Number.isFinite(start) || now < start)) || (hasEnd && (!Number.isFinite
- creatorbot_topup_fixed.js:633: пустая подпись или пустой текст — if (!Number.isInteger(from) || !Number.isInteger(to) || from < 0 || from > 1439 || to < 0 
- creatorbot_topup_fixed.js:635: пустая подпись или пустой текст — if (!(from <= to ? mins >= from && mins <= to : mins >= from || mins <= to)) return { acti
- creatorbot_topup_fixed.js:639: пустая подпись или пустой текст — if (!applies) return { active: false, text: "" };
- creatorbot_topup_fixed.js:650: пустая подпись или пустой текст — } catch (e) { return { active: false, text: "" }; }
- creatorbot_topup_fixed.js:3586: пустая подпись или пустой текст — feedback: { text: "" },
- creatorbot_topup_fixed.js: повторы подписей кнопок (800 шт.)

## Задачи в работу
- нет

## Находка
модель недоступна, реальных задач 0. PNG упоминаний: 5; creatorbot_topup_fixed.js:6393: PNG widget fallback — const pngMatch = getPath.match(/^\/widget\/(\d+)\.png$/);; creatorbot_topup_fixed.js:12113: PNG widget fallback — __photoForm.append("photo", new Blob([__photoBytes], { type: "image/png" }), "wi; tools/widget-wm-check.cjs:5: PNG widget fallback — const r = await fetch(`${BASE}/widget/28.png`);; ASCII/emoji таблиц: 80; Много ASCII-таблиц: 80; ai/agents/design/ux-research-agent.md: запрет PNG fallback; creatorbot_topup_fixed.js:535: длинная подпись кнопки — { type: "paragraph", text: "Основной — оплата ботов и хостинга. Партнёрский — рефералы + з; creatorbot_topup_fixed.js:590: длинная подпись кнопки — { type: "paragraph", text: "VIP действует на выбранного бота. Продление добавляет срок к т; creatorbot_topup_fixed.js:3646: длинная подпись кнопки — { type: "heading", size: 1, text: "🎄 Запустите собственного Telegram-бота" },; creatorbot_topup_fixed.js:3647: длинная подпись кнопки — { type: "paragraph", text: "Не нужно разрабатывать всё с нуля. Выберите готовую основу, из; creatorbot_topup_fixed.js:3678: длинная подпись кнопки — { type: "paragraph", text: "2. Изучите описание, пример и стоимость." },; creatorbot_topup_fixed.js:3679: длинная подпись кнопки — { type: "paragraph", text: "3. Нажмите «Купить», только если решение вам подходит." },; creatorbot_topup_fixed.js:3680: длинная подпись кнопки — { type: "paragraph", text: "4. Подключите своего бота через BotFather." }; creatorbot_topup_fixed.js:3698: длинная подпись кнопки — { type: "paragraph", text: "Выберите формат проекта. Следующим шагом вы опишете задачу." }; creatorbot_topup_fixed.js:396: пустая подпись или пустой текст — } catch (e) { return { text: "", vip: !!vipActive, limits: {}, freeLimits: {}, vipLimits: ; creatorbot_topup_fixed.js:626: пустая подпись или пустой текст — if (!["creator", "bots", "all", "specific"].includes(mode)) return { active: false, text: ; creatorbot_topup_fixed.js:630: пустая подпись или пустой текст — if ((hasStart && (!Number.isFinite(start) || now < start)) || (hasEnd && (!Number.isFinite; creatorbot_topup_fixed.js:633: пустая подпись или пустой текст — if (!Number.isInteger(from) || !Number.isInteger(to) || from < 0 || from > 1439 || to < 0 ; creatorbot_topup_fixed.js:635: пустая подпись или пустой текст — if (!(from <= to ? mins >= from && mins <= to : mins >= from || mins <= to)) return { acti; creatorbot_topup_fixed.js:639: пустая подпись или пустой текст — if (!applies) return { active: false, text: "" };; creatorbot_topup_fixed.js:650: пустая подпись или пустой текст — } catch (e) { return { active: false, text: "" }; }; creatorbot_topup_fixed.js:3586: пустая подпись или пустой текст — feedback: { text: "" },; creatorbot_topup_fixed.js: повторы подписей кнопок (800 шт.)
