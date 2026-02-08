from __future__ import annotations

from typing import Protocol


class LLMProvider(Protocol):
    def generate(self, system_prompt: str, user_message: str) -> str:
        """Send a chat completion request and return the assistant's reply."""
        ...
