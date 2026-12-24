# После коммита чата деплой делает Buffy

- У чатов Creator нет CLOUDFLARE_API_TOKEN, сами на staging они не выкладывают.
- После каждого «коммит … push OK» от чата: `bash tools/sync-deploy.sh` (fetch + reset origin/main + deploy). Одна команда, не два шага.
- Затем живые нажатия на @TestCreatorBotf_bot и скриншот. Отчёт Егору — только после этого.
