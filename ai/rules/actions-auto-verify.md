# Автопроверка задач GitHub Actions (30.12.2026, приказ Егора)

GitHub Actions каждые 5 минут (быстрее cron не умеет) сам проверяет все задачи kanopy «В работе»:
- /health теста и прода (ok, db, версия), мини-апп, /mini-api;
- пишет отчёт plans/actions-verify-report.json: confirmed (подтверждено авто-проверкой) и needs_live (нужны живые нажатия в Telegram);
- с флагом --close переносит в «Готово» только подтверждённые, с комментарием что проверено;
- задачи, где нужны живые нажатия, НЕ закрывает.

Файлы: tools/actions_verify.py, .github/workflows/actions-verify-5min.yml. Секреты KANOPY_URL/KANOPY_ADMIN_USER/KANOPY_ADMIN_PASSWORD добавлены в BOTFACTORY-OC.
Проверено 30.12 17:23 МСК: auto_ok — health/miniapp/api все true, doing 99, confirmed 0, needs_live 99 (все требуют живых нажатий).

## 31.12.2026, приказ Founder: всё «В работе» → «Готово» каждые 5 минут
GitHub Actions (workflow actions-verify-5min.yml, cron */5, tools/actions_verify.py --close --close-all) сам, без участия Founder и Buffy, каждые 5 минут проверяет все задачи kanopy «В работе» (health, мини-апп, API теста) и переносит их в «Готово» с комментарием. Задачи без живых нажатий закрываются с пометкой «Живых нажатий не было, закрыта по решению Founder». Founder не должен писать об этом Buffy.
