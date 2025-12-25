from __future__ import annotations

import json
import os
from typing import Any, Dict, Tuple


def _load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_json(path: str, obj: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def compare_runs(baseline_path: str, candidate_path: str, out_path: str) -> None:
    b = _load_json(baseline_path)
    c = _load_json(candidate_path)

    bmap = {x["id"]: x for x in b.get("cases", [])}
    cmap = {x["id"]: x for x in c.get("cases", [])}

    ids = sorted(set(bmap.keys()) | set(cmap.keys()))
    regressions = []
    improvements = []

    for i in ids:
        bi = bmap.get(i)
        ci = cmap.get(i)
        if not bi or not ci:
            continue
        if bi.get("passed") and not ci.get("passed"):
            regressions.append(i)
        if (not bi.get("passed")) and ci.get("passed"):
            improvements.append(i)

    out = {
        "baseline": {
            "file": os.path.basename(baseline_path),
            "pass_rate": b.get("summary", {}).get("pass_rate"),
        },
        "candidate": {
            "file": os.path.basename(candidate_path),
            "pass_rate": c.get("summary", {}).get("pass_rate"),
        },
        "diff": {
            "regressions": regressions,
            "improvements": improvements,
            "regression_count": len(regressions),
            "improvement_count": len(improvements),
        }
    }

    _save_json(out_path, out)
    print(f"Saved: {out_path}")
    print(f"Regressions: {len(regressions)} | Improvements: {len(improvements)}")
