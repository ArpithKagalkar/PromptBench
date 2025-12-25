from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from google import genai

from promptbench.llm.base import LLMResponse


@dataclass
class GeminiProvider:
    name: str = "gemini"
    model: str = "gemini-2.5-flash"
    temperature: float = 0.0
    max_output_tokens: Optional[int] = 1024
    use_structured_output: bool = True
    schema: Optional[Dict[str, Any]] = None
    api_key: Optional[str] = None

    def __post_init__(self) -> None:
        # If api_key is None, SDK reads GEMINI_API_KEY/GOOGLE_API_KEY from env automatically.
        self.client = genai.Client(api_key=self.api_key) if self.api_key else genai.Client()

    def generate(self, prompt: str, *, case_id: str | None = None) -> LLMResponse:
        config: Dict[str, Any] = {
            "temperature": self.temperature,
        }
        if self.max_output_tokens is not None:
            config["max_output_tokens"] = self.max_output_tokens

        # Strongly recommended for extraction: enforce JSON + schema.
        if self.use_structured_output and self.schema is not None:
            config.update(
                {
                    "response_mime_type": "application/json",
                    "response_json_schema": self.schema,
                }
            )

        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )

        usage: Dict[str, Any] = {"provider": self.name, "model": self.model}
        um = getattr(resp, "usage_metadata", None)
        if um is not None:
            usage.update(
                {
                    "prompt_tokens": getattr(um, "prompt_token_count", None),
                    "output_tokens": getattr(um, "candidates_token_count", None),
                    "total_tokens": getattr(um, "total_token_count", None),
                }
            )

        return LLMResponse(text=(resp.text or ""), usage=usage)
