# ИИ-память компании (30.12.2026, приказ Founder)

Основа: репозиторий https://github.com/mem0ai/mem0 (Apache-2.0, ~71 000 звёзд на 30.12.2026) — «слой памяти для ИИ-агентов»: факты о работе добавляются, ищутся по смыслу, обновляются и удаляются, чтобы агент не переспрашивал одно и то же.

## Что внедрено у нас

- Хранилище фактов: ai/memory/store.json (до 500 последних фактов, каждый с id, текстом, тегами, временем по МСК).
- Скрипт: tools/ai_memory.py, локальный и бесплатный, без API-ключей. Команды:
  - `python tools/ai_memory.py sync` — берёт новые факты из plans/self-improvement.md, ai/memory/lessons-learned.md, plans/autonomous-portfolio-2026-12-30.md, plans/github-actions-trusted-tasks.md;
  - `python tools/ai_memory.py search "запрос"` — поиск по словам, выводит 10 лучших;
  - `python tools/ai_memory.py add "факт"` — добавить факт вручную;
  - `python tools/ai_memory.py stats` — сколько фактов.
- Расписание: GitHub Actions workflow ai-memory-15min.yml запускает sync каждые 15 минут и сам коммитит новые факты в ai/memory/store.json.

## Правило для всех ролей и Buffy

1. Перед задачей: `python tools/ai_memory.py search "<тема>"` — вспомнить, что уже пробовали и что решили.
2. После задачи: факт о результате, ошибке или решении попадает в store через sync (достаточно строки `- ` в plans/self-improvement.md или ai/memory/lessons-learned.md).
3. Дубли не добавляются: одинаковый текст имеет тот же id.
4. Не писать в память пароли, токены, личные данные клиентов.
5. Облачный агент (mem0) можно подключить позже через `pip install mem0ai`, но только с ключом в секретах; без ключа работаем на локальном store.
