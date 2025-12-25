from __future__ import annotations
import json
import re
from typing import Any, Dict, Optional, Tuple


def _extract_first_json_object(text: str) -> Optional[str]:
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL | re.IGNORECASE)
    if fenced:
        return fenced.group(1).strip()

    start = text.find("{")
    if start == -1:
        return None

    depth = 0
    in_str = False
    escape = False

    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1].strip()

    return None


def parse_json_loose(model_output: str) -> Tuple[Optional[Dict[str, Any]], str]:
    chunk = _extract_first_json_object(model_output)
    if chunk is None:
        return None, "No JSON object found in output."

    try:
        obj = json.loads(chunk)
        if not isinstance(obj, dict):
            return None, "Extracted JSON is not an object."
        return obj, ""
    except json.JSONDecodeError as e:
        return None, f"JSON decode error: {e}"
