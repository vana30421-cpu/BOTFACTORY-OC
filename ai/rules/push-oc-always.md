# Пуш в BOTFACTORY-OC всегда через tools/push-oc.sh

- Клон botfactory-oc без настроенных учётных данных: обычный `git push` падает.
- Пуш: `bash tools/push-oc.sh` — берёт токен из secrets/github.env и не печатает его.
- Если пуш отклонён (remote ушёл вперёд): fetch → reset --hard FETCH_HEAD, затем перенести свои файлы и снова push. Rebase даёт конфликты в ai/orchestration и не нужен.
