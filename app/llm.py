"""LLM access for the research agent.

Honest design: if LLM_API_KEY is set, call an OpenAI-compatible chat
completions endpoint with plain urllib (no extra dependency — works with
OpenAI, Groq, OpenRouter, or any compatible server). If no key is set,
call_llm returns None and every agent falls back to a deterministic
rule-based implementation, so the graph and the eval run without a key.
"""
import json
import os
import urllib.request

LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
LLM_BASE_URL = os.environ.get(
    "LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")


def call_llm(prompt: str) -> str | None:
    """Return the model's reply, or None when no key is configured."""
    if not LLM_API_KEY:
        return None
    body = json.dumps({
        "model": LLM_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{LLM_BASE_URL}/chat/completions",
        data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {LLM_API_KEY}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except Exception as exc:  # noqa: BLE001 - surface as a clear failure
        raise RuntimeError(f"LLM call failed: {exc}") from exc
