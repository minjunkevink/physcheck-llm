"""OpenAI Chat Completions API (GPT-4o, etc.)."""

from __future__ import annotations

import os

import httpx

from physcheck.models.base import Completion, ModelAdapter


class OpenAIAdapter(ModelAdapter):
    def __init__(
        self,
        model: str = "gpt-4o",
        api_key: str | None = None,
        base_url: str = "https://api.openai.com/v1",
        timeout: float = 120.0,
    ) -> None:
        self.model = model
        self.name = f"openai:{model}"
        self._api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def complete(self, system: str, user: str) -> Completion:
        if not self._api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")
        url = f"{self._base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        body = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        with httpx.Client(timeout=self._timeout) as client:
            r = client.post(url, headers=headers, json=body)
            r.raise_for_status()
            data = r.json()
        text = data["choices"][0]["message"]["content"] or ""
        return Completion(text=text, raw=data)
