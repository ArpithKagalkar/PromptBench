from __future__ import annotations
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any


def normalize_currency(val: Any) -> Any:
    if val is None:
        return None
    if isinstance(val, str):
        v = val.strip().upper()
        symbol_map = {"€": "EUR", "$": "USD", "£": "GBP"}
        return symbol_map.get(v, v)
    return val


def normalize_date(val: Any) -> Any:
    if val is None or not isinstance(val, str):
        return val
    s = val.strip()

    # already ISO?
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%Y/%m/%d", "%d/%m/%Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            dt = datetime.strptime(s, fmt).date()
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass
    return val


def normalize_number(val: Any) -> Any:
    if val is None:
        return None
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return float(val)
    if isinstance(val, str):
        s = val.strip()
        s = s.replace("€", "").replace("$", "").replace("£", "")
        s = s.replace(",", "")
        try:
            return float(Decimal(s))
        except (InvalidOperation, ValueError):
            return val
    return val
