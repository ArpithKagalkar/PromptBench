from __future__ import annotations
import json
from dataclasses import dataclass
from typing import Any, Dict, Optional
from promptbench.llm.base import LLMResponse


@dataclass
class FixtureProvider:
    """
    Provider used to sanity-check the pipeline.
    It returns the expected JSON (passed in at call time via set_expected()).
    """
    name: str = "fixture"
    _expected_by_id: Dict[str, Dict[str, Any]] = None  # type: ignore

    def __post_init__(self) -> None:
        if self._expected_by_id is None:
            self._expected_by_id = {}

    def set_expected(self, case_id: str, expected: Dict[str, Any]) -> None:
        self._expected_by_id[case_id] = expected

    def generate(self, prompt: str, *, case_id: Optional[str] = None) -> LLMResponse:
        if case_id is None or case_id not in self._expected_by_id:
            # fallback: empty object
            out = "{}"
        else:
            out = json.dumps(self._expected_by_id[case_id], ensure_ascii=False)
        return LLMResponse(text=out, usage={"provider": self.name})
