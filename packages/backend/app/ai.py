"""Вызов модели Kimi (OpenAI-совместимый протокол) и учебный MOCK-режим."""
import httpx

from . import config

SYSTEM_PROMPT = (
    "Ты — ассистент сервиса ai-service. Отвечай по-русски, кратко и по делу."
)


def chat_completion(messages):
    """messages: [{"role": "system|user|assistant", "content": str}, ...].

    Возвращает {"content": str, "usage": {prompt_tokens, completion_tokens}}.
    """
    if config.MOCK_MODE:
        last = messages[-1]["content"] if messages else ""
        return {
            "content": (
                "[MOCK-режим: ключ Kimi не задан на сервере] "
                "Эхо вашего вопроса: " + last
            ),
            "usage": {"prompt_tokens": 0, "completion_tokens": 0},
        }

    payload = {
        "model": config.KIMI_MODEL,
        "messages": messages,
        "reasoning_effort": config.KIMI_REASONING_EFFORT,
    }
    with httpx.Client(timeout=config.KIMI_TIMEOUT_SECONDS) as client:
        response = client.post(
            config.KIMI_BASE_URL + "/chat/completions",
            headers={"Authorization": "Bearer " + config.KIMI_API_KEY},
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

    choice = data["choices"][0]
    usage = data.get("usage", {})
    return {
        "content": choice["message"]["content"],
        "usage": {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
        },
    }
