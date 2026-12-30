# ego-browser (ego lite): браузер для ИИ-агентов (30.12.2026, приказ Founder)

Репозиторий: https://github.com/citrolabs/ego-lite (MIT, ~30 500 звёзд на 30.12.2026).
Сайт и документация: https://lite.ego.app/ , https://lite.ego.app/document/ .
Суть: Chromium-браузер, где у человека и у ИИ-агентов свои Space (отдельные рабочие пространства). Агент работает в своём, пользователь продолжает в своём, вкладки не отбираются. Агент видит реальные входы, куки и вкладки.

## Установка

- macOS (Apple Silicon / Intel) и Windows: установщик с https://lite.ego.app/ или из README репозитория.
- Только skill без приложения: `npx skills add citrolabs/ego-lite`.
- Linux: на 30.12.2026 официального установщика нет (roadmap). Есть неофициальный хоcт iagogfe/ego-lite-linux.
- После установки один раз пройти онбординг в приложении: импорт данных Chrome, регистрация команды `ego-browser` в PATH.

## Как пользоваться агенту

1. Перед любой задачей в браузере: `ego-browser skill` и следовать выводу (там команды под установленную версию).
2. Команды дают JS-функции в странице: snapshot (страница текстом), click, fill, wait, navigate, capture.
3. Сначала snapshot, потом действия, потом проверка результата.
4. После сжатия контекста или `ego-browser upgrade` выполнить `ego-browser skill` снова.
5. Обновление: `ego-browser upgrade`.

## Наши ограничения и правило

- Наш облачный сервер на Linux: там ego lite пока не запускается. Поэтому в облаке продолжаем работать через Playwright (preview_playwright).
- На компьютере с Windows или macOS (когда появится) ego-browser становится основным браузером для живых нажатий в Telegram Web, проверок бота и сбора данных с входами.
- Никаких секретов и паролей в команды не писать; входы берутся из профиля браузера.
- Каждое внедрение и проверка — с записью в plans/self-improvement.md.

## Файлы skill

Скопированы в work/skills/ego-browser: SKILL.md, references/install.md.
