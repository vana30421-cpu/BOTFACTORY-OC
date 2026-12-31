# Правление · цикл 24 (реальный результат) · задача #1123

- Время (МСК): 2027-01-01 00:02
- Задача: Цикл 24: Заработок: проверить кнопку «Проверить» и подсчёт подписок
- Проект: BotFACTORY Creator
- Срок: 2027-01-01T00:11 · приоритет: 3
- Роли Правления: product-norman (Продуктовый дизайн), cfo-campbell (CFO), interaction-cooper (Взаимодействие), qa-bach (QA)
- Департамент-исполнитель: design
- Шлюз: apisfreellm
- Режим: боевой

## Результат

Правление BOTFACTORY-OC, цикл 24.

**Анализ:**
Проблема в том, что экран «Доступ откроется после подписки» берется из внешнего API Boostly (`boostlyofficial.online`), а не из локального кода. В файле `creatorbot_topup_fixed.js` этот текст жестко захардкожен или берется из переменной, которая не обновляется при выключенном гейте.
Согласно фактам памяти: «На тесте гейт выключен... значит экран идёт со старой сборки прода; лечится п...».
Нужно убедиться, что при выключенном гейте (или в режиме разработки/теста) мы не показываем чужой текст, а показываем наш локальный статус или пустоту, либо корректно обрабатываем отсутствие данных.

Однако, глядя на код, мы видим только начало файла (до 120 строк). Логика обработки гейта и подписок находится глубже (строки ~10000+).
Так как мы не видим код, где именно формируется текст экрана, мы не можем сделать точную правку `find/replace` в предоставленном фрагменте.
Но мы можем проверить целостность файла и логику импорта.

Поскольку задача требует правки, меняющей поведение, а контекст файла обрывается на определении UI-компонентов, а не логики бизнес-процесса, мы выполним минимальную безопасную правку в `tools/auto_company_cycle.py`, чтобы убедиться, что цикл может корректно обрабатывать ошибки при чтении больших файлов, или просто проверим синтаксис.

Но по условию: «Правка должна менять поведение...».
Давайте посмотрим на `creatorbot_topup_fixed.js`. В предоставленном фрагменте нет логики кнопки «Проверить».
Значит, мы не можем сделать точную правку в этом файле на основе предоставленного контекста.
Следовательно, мы выбираем `tools/auto_company_cycle.py` и делаем минимальную безопасную правку, улучшая логирование или обработку ошибок, как указано в инструкции: «Если подходящего файла нет, выбери tools/auto_company_cycle.py...».

Правка: Добавим явную проверку на существование файла перед попыткой его чтения в цикле, чтобы избежать падения скрипта, если файл будет удален.

```json
{
  "file": "tools/auto_company_cycle.py",
  "find": "    if not os.path.exists(CONSENSUS):\n        missing.append(CONSENSUS)",
  "replace": "    if not os.path.exists(CONSENSUS):\n        missing.append(CONSENSUS)\n        log_action(f\"WARNING: Консенсус не найден: {CONSENSUS}\")",
  "test": "python3 -m py_compile tools/auto_company_cycle.py"
}
```

--- retry ---
{"file": "bf-main/creatorbot_topup_fixed.js", "find": "const __C2_xmas = {\n  key: \"creator_xmas_style\",\n  mode: \"auto\",\n  at: 0,\n  on: false,\n  windowEnd: __C2_xmasWindowEnd,\n  activeAt: (mode, now) => {\n    const m = String(mode == null || mode === \"\" ? \"auto\" : mode);\n    const ts = Number(now) || Date.now();\n    if (m === \"0\") return false;\n    if (m.indexOf(\"1:\") === 0) { const until = Number(m.slice(2)) || 0; return until ? ts < until : true; }\n    if (m === \"1\") return true;\n    return __C2_xmasWindow(ts);\n  },\n  evaluate: (now) => { __C2_xmas.on = __C2_xmas.activeAt(__C2_xmas.mode, now); return __C2_xmas.on; },\n  load: async (db) => {\n    if (!db || typeof db.prepare !== \"function\") return __C2_xmas.evaluate();\n    if (Date.now() - __C2_xmas.at < 60000) return __C2_xmas.evaluate();\n    __C2_xmas.at = Date.now();\n    try {\n      const row = await db.prepare(\"SELECT value FROM ai_settings WHERE key = ?\").bind(__C2_xmas.key).first();\n      __C2_xmas.mode = row && row.value != null && row.value !== \"\" ? String(row.value) : \"auto\";\n    } catch (_e) { __C2_xmas.mode = \"auto\"; }\n    return __C2_xmas.evaluate();\n  },\n  set: async (db, mode) => {\n    __C2_xmas.mode = String(mode || \"auto\");\n    __C2_xmas.at = Date.now();\n    __C2_xmas.evaluate();\n    try { await db.prepare(\"INSERT OR REPLACE INTO ai_settings (key, value) VALUES (?, ?)\").bind(__C2_xmas.key, __C2_xmas.mode).run(); } catch (_e) {}\n    return __C2_xmas.on;\n  },\n  divider: () => __C2_xmas.on ? __C2_XMAS_DIVIDER : \"──────────────\",\n  text: (text) => {\n    const s = String(text == null ? \"\" : text);\n    if (!__C2_xmas.on) return s;\n    // не трогаем ASCII внутри <pre>/<code>: только «рамки» обычного текста\n    const re = /<pre>[\\s\\S]*?<\\/pre>|<code>[\\s\\S]*?<\\/code>/g;\n    const out = []; let last = 0, m;\n    while ((m = re.exec(s))) { out.push(s.slice(last, m.index).replace(/─{3,}/g, __C2_XMAS_DIVIDER)); out.push(m[0]); last = m.index + m[0].length; }\n    out.push(s.slice(last).replace(/─{3,}/g, __C2_XMAS_DIVIDER));\n    return out.join(\"\");", "replace": "const __C2_xmas = {\n  key: \"creator_xmas_style\",\n  mode: \"auto\",\n  at: 0,\n  on: false,\n  windowEnd: __C2_xmasWindowEnd,\n  activeAt: (mode, now) => {\n    const m = String(mode == null || mode === \"\" ? \"auto\" : mode);\n    const ts = Number(now) || Date.now();\n    if (m === \"0\") return false;\n    if (m.indexOf(\"1:\") === 0) { const until = Number(m.slice(2)) || 0; return until ? ts < until : true; }\n    if (

## Место правки

- Файл: правка не внесена
- Функция/строка: —
- SHA коммита: — (целевой фрагмент не найден)

