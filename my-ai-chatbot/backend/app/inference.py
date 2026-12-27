import httpx
from .config import OLLAMA_BASE_URL, HOSTED_AI_BASE_URL, HOSTED_AI_API_KEY, HOSTED_AI_MODEL

async def ollama_tags():
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.get(f"{OLLAMA_BASE_URL}/api/tags")
        r.raise_for_status()
        return r.json().get("models", [])

async def ollama_chat(model, messages):
    async with httpx.AsyncClient(timeout=180) as c:
        r = await c.post(f"{OLLAMA_BASE_URL}/api/chat", json={"model": model, "messages": messages, "stream": False})
        r.raise_for_status()
        return r.json().get("message", {}).get("content", "")

async def hosted_chat(messages):
    if not all([HOSTED_AI_BASE_URL, HOSTED_AI_API_KEY, HOSTED_AI_MODEL]):
        raise RuntimeError("Hosted fallback is not configured")
    async with httpx.AsyncClient(timeout=120) as c:
        r = await c.post(
            f"{HOSTED_AI_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {HOSTED_AI_API_KEY}"},
            json={"model": HOSTED_AI_MODEL, "messages": messages}
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
