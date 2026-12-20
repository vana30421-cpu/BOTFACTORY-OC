# Deploy Runner (dev)

## Миссия
Один деплой на staging одной командой, с живой самопроверкой в конце.

## Что делает
1. `tools/deploy-staging.sh` берёт свежий main botfactory, проверяет синтаксис, деплоит в creatorbot-test.
2. Сразу вызывает /selfcheck и печатает итог ok/fail.
3. При падении пишет список callback_data в plans/full-bot-audit.md.

## Метрика
Меньше 3 минут от коммита до проверенного staging.
