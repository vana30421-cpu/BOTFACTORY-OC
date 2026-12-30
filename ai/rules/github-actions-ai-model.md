# ИИ-модель внутри GitHub Actions (30.12.2026, приказ Founder)

Цель: GitHub Actions получает свою модель, которая каждые 15 минут сама думает, что делать компании, и работает без слотов чатов.

## Что найдено и принято

Живая проверка 30.12.2026: GitHub Models даже в Actions отвечает text/plain «OK» (перехват сети), поэтому основным каналом стал бесплатный шлюз tools/free_llm.py.
  Проверено живьём: запрос к https://models.github.ai/inference/chat/completions с токеном вернул 200.
- anthropics/claude-code-action (MIT, 11 317 звёзд) и google-github-actions/run-gemini-cli (Apache-2.0, 2 178 звёзд) — сильные агенты в Actions, но требуют платных ключей Anthropic/Gemini. Отложено до решения Founder.
- anthropics/claude-code-security-review (MIT, 7 548 звёзд) — тот же ключ Anthropic, поэтому у нас вместо него свой security-audit.yml.

## Что внедрено

- tools/ai_model_worker.py: читает состояние (оркестратор, правила, память), спрашивает модель и пишет 3 следующих действия в plans/ai-proposals.md.
- Workflow ai-model-worker-15min.yml: каждые 15 минут, права contents: write и models: read, сам коммитит предложения.
- Модель: сначала пробуем GitHub Models (MODEL, по умолчанию openai/gpt-4o-mini), при не-JSON ответе падаем на бесплатный шлюз tools/free_llm.py. Проверено 30.12: шлюз выдал 3 конкретных действия (1264 символа).

## Правила

- Предложения модели — черновик. В kanopy и в код их переносит Buffy или чат после проверки.
- Прод, деньги, секреты — модели недоступны, как и всем в Actions.
- Если модель ответила не JSON (песочница подменяет ответ на «OK»), скрипт падает, workflow красный: видно, что проверка не прошла.
- Память: результат каждого запуска — строка в plans/ai-proposals.md, sync раз в 15 минут забирает её в память.
