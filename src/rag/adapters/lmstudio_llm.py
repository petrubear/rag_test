from __future__ import annotations

import httpx


class LMStudioLLM:
    def __init__(self, base_url: str, model: str) -> None:
        self._url = f"{base_url}/v1/chat/completions"
        self._model = model

    def generate(self, system_prompt: str, user_message: str) -> str:
        payload = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.3,
        }
        resp = httpx.post(self._url, json=payload, timeout=300.0)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
