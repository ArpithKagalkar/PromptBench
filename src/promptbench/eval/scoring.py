from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List
from promptbench.eval.schema_validate import validate_schema
from promptbench.extraction.normalize import normalize_currency, normalize_date, normalize_number


@dataclass
class ScoreResult:
    passed: bool
    overall_score: float
    field_scores: Dict[str, float]
    schema_errors: List[str]


def score_extraction(
    pred: Dict[str, Any],
    expected: Dict[str, Any],
    schema: Dict[str, Any],
    *,
    threshold: float = 0.85
) -> ScoreResult:
    schema_errors = validate_schema(pred, schema)

    props = schema.get("properties", {})
    fields = [f for f in props.keys() if f in expected]

    hits = 0.0
    total = 0.0
    field_scores: Dict[str, float] = {}

    for f in fields:
        total += 1.0
        p = pred.get(f, None)
        e = expected.get(f, None)

        if f == "currency":
            p, e = normalize_currency(p), normalize_currency(e)
        if f.endswith("_date"):
            p, e = normalize_date(p), normalize_date(e)
        if f.endswith("_amount"):
            p, e = normalize_number(p), normalize_number(e)

        ok = (p == e)
        field_scores[f] = 1.0 if ok else 0.0
        hits += field_scores[f]

    overall = hits / total if total else 0.0
    passed = (len(schema_errors) == 0) and (overall >= threshold)

    return ScoreResult(
        passed=passed,
        overall_score=overall,
        field_scores=field_scores,
        schema_errors=schema_errors,
    )
