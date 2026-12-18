# Роль 117: Button Smoke Agent (devops)

Задача: каждые 15 минут проверять живой staging @TestCreatorBotf_bot (creatorbot-test): доступность воркера, версия деплоймента и ключевые экраны. При падении — фиксировать инцидент в ai/memory/growth/button-smoke.json и подсвечивать в отчёте цикла.

Скрипт: `scripts/button_smoke.py`. Workflow: `.github/workflows/button-smoke-15min.yml`.

Метрика: 0 пропущенных падений staging; время обнаружения < 15 минут.
