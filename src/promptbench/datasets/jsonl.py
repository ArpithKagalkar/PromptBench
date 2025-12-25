from __future__ import annotations

import json
from typing import List
from promptbench.datasets.types import Case


def load_jsonl(path: str) -> List[Case]:
    cases: List[Case] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            cases.append(
                Case(
                    id=row["id"],
                    task=row.get("task", "unknown"),
                    input=row["input"],
                    expected=row.get("expected", {}),
                    meta=row.get("meta", {}),
                )
            )
    return cases
