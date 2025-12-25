from __future__ import annotations
from typing import Any, Dict, List


def to_markdown(run: Dict[str, Any]) -> str:
    s = run.get("summary", {})
    lines = []
    lines.append(f"# PromptBench Report")
    lines.append("")
    lines.append(f"- Total: {s.get('total')}")
    lines.append(f"- Passed: {s.get('passed')}")
    lines.append(f"- Pass rate: {s.get('pass_rate'):.2%}" if isinstance(s.get("pass_rate"), float) else f"- Pass rate: {s.get('pass_rate')}")
    lines.append("")

    fails = [c for c in run.get("cases", []) if not c.get("passed")]
    if fails:
        lines.append("## Failures")
        for c in fails[:20]:
            lines.append(f"- {c.get('id')}: parse_error={c.get('parse_error')} schema_errors={len(c.get('schema_errors', []))}")
    return "\n".join(lines)
