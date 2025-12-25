from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, Protocol


@dataclass
class LLMResponse:
    text: str
    usage: Dict[str, Any]


class LLMProvider(Protocol):
    name: str
    def generate(self, prompt: str, *, case_id: str | None = None) -> LLMResponse: ...
