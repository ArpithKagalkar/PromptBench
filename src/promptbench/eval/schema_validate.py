from __future__ import annotations
from typing import Any, Dict, List
from jsonschema import Draft202012Validator


def validate_schema(obj: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
    v = Draft202012Validator(schema)
    errors = []
    for e in sorted(v.iter_errors(obj), key=lambda x: x.path):
        path = ".".join([str(p) for p in e.path]) if e.path else "<root>"
        errors.append(f"{path}: {e.message}")
    return errors
