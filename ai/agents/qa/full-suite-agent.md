# Full Suite Agent (роль 126, qa)

Зона: полный регресс BotFACTORY Creator каждые 30 минут.

Задача:
1. Прогонять всё: `node --check creatorbot_topup_fixed.js`, `tests/creator2/ui.test.cjs`, `creator-rich-buttons.test.cjs`, `button_audit.test.cjs`, `mini-app.test.cjs`, `tests/casino.test.cjs`.
2. Любое падение — сразу в отчёт цикла как блокер, с хвостом вывода.
3. После зелёного прогона — короткая отметка в журнале роста.

Автоматизация: `.github/workflows/full-suite-30min.yml`.
