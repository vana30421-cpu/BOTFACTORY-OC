#!/usr/bin/env python3
"""Бесплатный LLM без ключей: перебор публичных keyless-шлюзов (OpenAI-совместимые)."""
import json, urllib.request, time, sys

ENDPOINTS = [
    ("apisfreellm", "https://api.apisfreellm.com/v1/chat/completions", "free-ai", None),
    ("kilo", "https://ai-gateway.kilo.ai/api/v1/chat/completions", "kilo-auto/free", None),
    ("grexlabs", "https://api.grexlabs.in/api/v1/chat/completions", "auto:free", None),
    ("vlmrun", "https://gateway.vlm.run/openai/chat/completions", None, None),
    ("pollinations", "https://text.pollinations.ai/openai", "openai-fast", 46),
]

_DOWN = {}

def chat(messages, max_tokens=1200, temperature=0.2, timeout=90):
    errs = []
    now = time.time()
    for name, url, model, cooldown in ENDPOINTS:
        if _DOWN.get(name, 0) > now:
            errs.append(f"{name}: на паузе")
            continue
        body = {"messages": messages, "max_tokens": max_tokens, "temperature": temperature}
        if model: body["model"] = model
        if name == "vlmrun": body["model"] = "public"
        if name == "kilo": body["max_tokens"] = max(max_tokens, 900)
        def _once():
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.loads(r.read().decode())
            m = d["choices"][0]["message"]
            return (m.get("content") or m.get("reasoning") or "")
        try:
            try:
                txt = _once()
            except Exception as e1:
                if "429" not in str(e1):
                    raise
                time.sleep(4)
                txt = _once()
            if txt and txt.strip():
                return name, txt
            errs.append(f"{name}: пустой ответ")
        except Exception as e:
            errs.append(f"{name}: {str(e)[:80]}")
            if cooldown:
                _DOWN[name] = time.time() + cooldown * 60
            continue
    raise RuntimeError("все шлюзы недоступны: " + " | ".join(errs))

if __name__ == "__main__":
    name, txt = chat([{"role": "user", "content": " ".join(sys.argv[1:]) or "Скажи одно слово: работает"}])
    print(f"[{name}] {txt[:300]}")


# ---- Второй рабочий канал: GitHub Models (бесплатный тариф по токену GitHub, сильные модели gpt-4.1/gpt-4o) ----
import os as _os


def _gh_token():
    tok = _os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        return tok
    p = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "secrets", "github.env")
    try:
        for ln in open(p, encoding="utf-8"):
            if ln.startswith("GITHUB_TOKEN="):
                return ln.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return ""


def chat_strong(messages, max_tokens=1200, temperature=0.2, timeout=90, model=None):
    """Сильная модель на GitHub Models; при отказе падает на бесплатные шлюзы keyless."""
    tok = _gh_token()
    model = model or _os.environ.get("STRONG_MODEL", "openai/gpt-4.1")
    if tok:
        body = {"model": model, "messages": messages,
                "max_tokens": max_tokens, "temperature": temperature}
        req = urllib.request.Request(
            "https://models.github.ai/inference/chat/completions",
            data=json.dumps(body).encode(), method="POST",
            headers={"Content-Type": "application/json", "Accept": "application/json",
                     "Authorization": "Bearer " + tok, "User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.loads(r.read().decode())
            m = d["choices"][0]["message"]
            txt = (m.get("content") or m.get("reasoning") or "").strip()
            if txt:
                return "github:" + model, txt
        except Exception:
            pass
    return chat(messages, max_tokens=max_tokens, temperature=temperature, timeout=timeout)
