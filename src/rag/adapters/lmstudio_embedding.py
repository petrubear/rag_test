from __future__ import annotations

import httpx


class LMStudioEmbedding:
    def __init__(self, base_url: str, model: str) -> None:
        self._url = f"{base_url}/v1/embeddings"
        self._model = model

    def embed(self, texts: list[str]) -> list[list[float]]:
        payload: dict = {"input": texts}
        if self._model:
            payload["model"] = self._model

        resp = httpx.post(self._url, json=payload, timeout=120.0)
        resp.raise_for_status()
        data = resp.json()["data"]
        # Sort by index to guarantee order matches input
        data.sort(key=lambda d: d["index"])
        return [d["embedding"] for d in data]
