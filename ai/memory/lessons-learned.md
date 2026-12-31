# Lessons Learned

**Scope:** what worked and what failed, company-wide, long-lived.

## What's stored
For each completed project, incident, or experiment: what worked, what failed, technical debt created, customer feedback, and process improvements.

## Lifetime
Permanent — this is the compounding asset of the company.

## Writers / readers
Written by the [Continuous Improvement Engine](../orchestration/continuous-improvement-engine.md) after every outcome; read by the [Planner](../orchestration/planner.md) so past mistakes are not repeated.

## Rule
**Failure without a recorded lesson is unacceptable.** Every retrospective and [incident report](../../handbook/templates/documents/incident-report.md) contributes here.


## 2026-12-10 — Separate connector requests from runtime executions
- **Observed:** a ChatGPT connector request is not a CompanyOS runtime run and cannot truthfully be inserted into the runtime retrospective as if the orchestrator executed it.
- **Preventive action:** record external project requests in the project request ledger with their source; reserve runtime ledger/improvement journal for actual orchestrator runs.
- **Metric:** audit events whose execution surface and provenance are explicit.

## Самосовершенствование и саморазвитие (обязательно)

- После каждого ответа обязателен разбор самосовершенствования и саморазвития.
- Обязательно внедрять исправления по итогам разбора.

## Ночные фоновые циклы: работать молча, а не пустым NO_REPLY (30.12.2026)

- Ошибка: 00:05–00:20 все фоновые пробуждения вернули пустой ответ, работа не шла.
- Причина: в промптах стояло «23:10–06:00 ровно NO_REPLY», агент понял это как право ничего не делать.
- Правило: в тихие часы цикл обязан реально выполнить шаг (gw-runner, живая проверка бота, D1, деплой, задача kanopy) и только потом молчать. Пустой цикл — нарушение.
- Исправление: переписаны промпты фоновых будильников и правило в скретчпаде.
- 2026-12-30: если живая проверка Telegram Web не меняет экраны, сначала проверять ограничения аккаунта («Your Account is Frozen», «Only Premium users can message»), а не код проверки.
- 2026-12-31 урок: Telegram Web сессия живёт недолго при двух параллельных входах (браузер + Actions). Не экспортировать состояние повторно, пока Actions использует то же; при смене экспорта старую сессию Telegram отзывает.
- 2026-12-31: экран «Доступ откроется после подписки» — это текст Boostly OP-гейта (поле text из https://www.boostlyofficial.online/v1/gate), не наш текст. Искать его в коде бесполезно. На тесте гейт выключен (creatorbot_topup_fixed.js ~10036-10047), значит экран идёт со старой сборки прода; лечится прод-деплоем новой сборки, а не правкой кода.
- 2026-12-31: не доверять «зелёным» прогонам, которые ничего не делают. Оркестратор департаментов 5 дней показывал success, а kanopy не двигался: CLI искался по несуществующему пути и в workflow не было переменных доступов. Проверять не только exit code, но и число реально выполненных задач и строку CYCLE= в логе прогона.

## 2026-12-31 17:44 МСК — push в Actions молча терял state
Причина красной проверки workforce-activity-watch: orchestrator и self-improve делали `git push || true` без pull, push отклонялся (fetch first), state и лог не доезжали до main. Лечение: retry-цикл `git pull --rebase -X theirs --autostash && git push` в обоих workflow, self-improve теперь дописывает сводку в plans/self-improvement.md (его и проверяет сторож). Локальный прогон сторожа: TOTAL_FAILS 0, цикл 5 мин, лог 2 мин.
