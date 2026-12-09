"""OpenAI-compatible LLM client wrapper for FPT Cloud API."""

from typing import Optional
from openai import OpenAI
from src.config import settings


class LLMClient:
    def __init__(
        self,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> None:
        self.model_name = model_name or settings.default_llm_model
        key = api_key or settings.fpt_api_key
        if not key:
            raise ValueError("Missing FPT_API_KEY. Please set it in your .env file.")
        self.client = OpenAI(api_key=key, base_url=base_url or settings.fpt_api_url)

    def chat(
        self,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 1024,
    ) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return (response.choices[0].message.content or "").strip()
