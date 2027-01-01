# Алгоритмы саморазвития и памяти (выбраны без платных ключей)

## Саморазвитие агента (без платных ключей)
1. Reflexion — https://github.com/MartinCastroAlvarez/langgraph-reflection-agent (MIT, локально qwen3:4b через Ollama, есть fake-провайдер без сети).
2. Self-improving loop — https://github.com/anushapundir/eval-loop (локальная модель по умолчанию, платный judge только по запросу).
3. Self-evolving agent — https://github.com/haketorigumon/Darwin-Godel-Machine (Ollama, без ключей; официальный DGM требует ключи — не использовать).

Альтернативы: https://github.com/hop-top/evol, https://github.com/ANative-Lab/EvoAgentX, https://github.com/ReflexioAI/reflexio.

## Память (без платных ключей)
1. mem0 — https://github.com/mem0ai/mem0 (Ollama + sentence-transformers локально, storage локальный Qdrant/SQLite).
2. Letta (MemGPT) — https://github.com/letta-ai/letta (letta --backend local connect ollama, MemFS git-backed).
3. Локальная векторная память — https://github.com/chroma-core/chroma-mcp (локальный Chroma); альтернативы: https://github.com/doobidoo/mcp-memory-service, https://github.com/TinySuiteHQ/TinyContext.

## Правило
Перед работой каждый робот и агент читает ai/memory/store.json и ai/rules. После работы пишет короткую запись (что сделано, причина, правило) в plans/self-improvement.md или ai/memory/lessons-learned.md, чтобы попало в память при sync.
