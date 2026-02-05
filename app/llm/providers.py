from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings


class ChatLLM(Protocol):
    def chat(self, messages: list[dict]) -> str:
        ...


@dataclass
class OpenAIChat:
    api_key: str
    model: str
    base_url: str = "https://api.openai.com/v1"

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    def chat(self, messages: list[dict]) -> str:
        url = f"{self.base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {"model": self.model, "messages": messages, "temperature": 0.2}
        with httpx.Client(timeout=90) as client:
            r = client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
        return data["choices"][0]["message"]["content"]


def get_llm() -> ChatLLM:
    if settings.llm_provider == "ollama":
        # Ollama can expose an OpenAI-compatible endpoint: http://localhost:11434/v1
        return OpenAIChat(api_key="ollama", model=settings.ollama_model, base_url=settings.ollama_base_url)

    # default openai
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is required for LLM_PROVIDER=openai")
    return OpenAIChat(api_key=settings.openai_api_key, model=settings.openai_model)
