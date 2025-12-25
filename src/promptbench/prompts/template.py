from __future__ import annotations
import json
from typing import Any, Dict


def render_prompt(template_text: str, schema: Dict[str, Any], input_text: str) -> str:
    return (
        template_text
        .replace("{schema_json}", json.dumps(schema, ensure_ascii=False, indent=2))
        .replace("{input_text}", input_text)
    )
