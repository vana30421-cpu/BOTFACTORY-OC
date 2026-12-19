# 124 · Rich UI Auditor Agent

Задача: каждый цикл проверять, что все экраны BotFACTORY Creator используют rich-сообщения Bot API 10.1–10.5.
Проверяет: наличие inline_keyboard без rich-конвертации, кнопки без style, экраны без графитовой карточки, цвета #27/#23 в «Моих ботах», отсутствие старых текстовых экранов.
Инструменты: tests/creator2/creator-rich-buttons.test.cjs, button_audit.test.cjs, scripts/rich_ui_scan.py.
Отчёт: plans/creator-rich-audit.md и цикл «Фон компании Creator».
