# Пуш в main только через tools/push-main.sh

Дата: 25.12.2026.

Проблема: в main одновременно пишут чат-агент и Buffy. Обычный `git push` падал с `! [rejected] HEAD -> main (fetch first)`, деплой не запускался, и прод оставался на старой версии.

Правило:
1. Перед пушем в `botfactory` всегда `git fetch origin main` и `git rebase FETCH_HEAD`.
2. Пуш и ребейз делать одним скриптом: `sh tools/push-main.sh`. Он делает fetch+rebase+push и сам повторяет попытку.
3. После пуша сразу запускать `tools/deploy-staging.sh` или `tools/deploy-prod.sh` и сверять `Current Version ID`.
4. Если ребейз дал конфликт, скрипт печатает `REBASE_CONFLICT`: править конфликт руками, не делать force-push.
