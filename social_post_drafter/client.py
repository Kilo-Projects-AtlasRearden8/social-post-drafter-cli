"""OpenAI-compatible HTTP client using only the standard library."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .config import DEFAULT_MAX_TOKENS, DEFAULT_TEMPERATURE


class DrafterError(RuntimeError):
    """Raised when the drafter cannot reach or parse the LLM endpoint."""


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


class OpenAICompatibleClient:
    """Minimal client for OpenAI-compatible /chat/completions endpoints."""

    def __init__(
        self,
        endpoint: str,
        model: str,
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        timeout: float = 30.0,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

    def chat(self, messages: list[ChatMessage]) -> str:
        """Send a chat request and return the assistant's message text."""
        url = f"{self.endpoint}/chat/completions"
        body = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        data = json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.URLError as exc:
            raise DrafterError(f"cannot reach endpoint {url}: {exc}") from exc
        except Exception as exc:  # network boundary: never leak raw exceptions
            raise DrafterError(f"endpoint request failed: {exc}") from exc

        try:
            payload = json.loads(raw)
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise DrafterError(
                f"unexpected endpoint response: {raw[:200]!r}"
            ) from exc
        return str(content).strip()
