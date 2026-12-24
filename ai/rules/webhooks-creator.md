# Вебхуки Creator: адреса и секреты (проверено 24.12.2026 17:46)

Файл: `creatorbot_topup_fixed.js` в репозитории botfactory. Тест: https://creatorbot-test.vana30421.workers.dev, прод — тот же путь на домене рабочего воркера.

| Путь | Для чего | Подпись |
| --- | --- | --- |
| `/flowlinks-webhook` (алиасы `/flowlinks-factory-webhook`, `/flowly-factory-webhook`) | FlowLinks Factory, подписки и отписки ОП | X-Signature, HMAC-SHA256, секрет FLOWLY_WEBHOOK_SECRET |
| `/flowlinks-earn-webhook` (алиасы `/flowlinks-earn`, `/earn-webhook`, `/flowly-earn-webhook`) | «Заработать», подписки и отписки | X-Signature, HMAC-SHA256, FLOWLY_WEBHOOK_SECRET (если секрет пуст — без проверки); на отписке отмена claim и удержание payout |
| `/flowly-webhook` | Flowly (@motiv_app) | X-Flowly-Signature, FLOWLY_WEBHOOK_SECRET |
| `/neoads-webhook` | NeoAds (@NeoAdsAgent) | без проверки подписи |
| `/xrocket-webhook`, `/mgram-webhook`, `/piar-webhook`, `/boostly-webhook`, `/darkboost-webhook`, `/unsubscribe-webhook` (`/integration-webhook`) | старые интеграции | по коду |

Секрет: `FLOWLY_WEBHOOK_SECRET` (env воркера или config SYSTEM_GLOBAL.FLOWLY_WEBHOOK_SECRET). Подпись = `sha256=` + hex HMAC от сырого тела; префикс `sha256=` можно не слать.
Секреты искать не в коде: `grep -n "pathname ===" creatorbot_topup_fixed.js` и рядом `expectedSecret`.
