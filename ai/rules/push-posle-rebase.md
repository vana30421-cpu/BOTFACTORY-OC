# Пуш в main только после rebase (25.12.2026)

Проблема: пуш отчёта в botfactory main отклонён (fetch first), потому что чат параллельно пушит в main.

Правило: перед каждым пушем в botfactory (и BOTFACTORY-OC) сначала `git fetch origin main && git rebase origin/main`, затем push. Если конфликт — не force-push, разобрать и повторить.
