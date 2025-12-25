from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class Case:
    id: str
    task: str
    input: str
    expected: Dict[str, Any]
    meta: Dict[str, Any]
