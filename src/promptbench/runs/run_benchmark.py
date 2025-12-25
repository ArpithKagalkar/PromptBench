from __future__ import annotations

import json
import os
import time
from datetime import datetime
from typing import Any, Dict

from promptbench.datasets.jsonl import load_jsonl
from promptbench.prompts.template import render_prompt
from promptbench.extraction.json_repair import parse_json_loose
from promptbench.eval.scoring import score_extraction
from promptbench.llm.fixture import FixtureProvider
from promptbench.llm.gemini import GeminiProvider

def _load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _save_json(path: str, obj: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def run_benchmark(
    *,
    provider: str,
    dataset_path: str,
    schema_path: str,
    prompt_path: str,
    out_path: str,
    threshold: float,
    model: str = "gemini-2.5-flash",
    temperature: float = 0.0,
    max_output_tokens: int | None = 1024,
    use_structured_output: bool = True,
) -> None:
    schema = _load_json(schema_path)
    template = _read_text(prompt_path)
    cases = load_jsonl(dataset_path)

    # Provider selection (MVP)
    if provider == "fixture":
        llm = FixtureProvider()
        for c in cases:
            llm.set_expected(c.id, c.expected)
    elif provider == "gemini":
        llm = GeminiProvider(
            model=model,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            use_structured_output=use_structured_output,
            schema=schema,
        )
    else:
        raise ValueError(f"Unknown provider: {provider}")

    started = datetime.utcnow().isoformat() + "Z"
    out = {
        "run": {
            "started_at": started,
            "provider": provider,
            "schema_id": schema.get("$id"),
            "dataset": os.path.basename(dataset_path),
            "threshold": threshold,
        },
        "summary": {},
        "cases": [],
    }

    passed = 0
    for c in cases:
        prompt = render_prompt(template, schema, c.input)

        t0 = time.time()
        resp = llm.generate(prompt, case_id=c.id)
        latency_ms = int((time.time() - t0) * 1000)

        pred_obj, parse_err = parse_json_loose(resp.text)
        if pred_obj is None:
            out["cases"].append({
                "id": c.id,
                "passed": False,
                "parse_error": parse_err,
                "raw_output": resp.text[:2000],
                "usage": resp.usage,
                "latency_ms": latency_ms,
                "meta": c.meta,
            })
            continue

        score = score_extraction(pred_obj, c.expected, schema, threshold=threshold)
        if score.passed:
            passed += 1

        out["cases"].append({
            "id": c.id,
            "passed": score.passed,
            "overall_score": score.overall_score,
            "field_scores": score.field_scores,
            "schema_errors": score.schema_errors,
            "pred": pred_obj,
            "expected": c.expected,
            "usage": resp.usage,
            "latency_ms": latency_ms,
            "meta": c.meta,
        })

    total = len(cases)
    out["summary"] = {
        "total": total,
        "passed": passed,
        "pass_rate": (passed / total) if total else 0.0,
        "finished_at": datetime.utcnow().isoformat() + "Z",
    }

    _save_json(out_path, out)
    print(f"Saved: {out_path}")
    print(f"Pass rate: {out['summary']['pass_rate']:.2%} ({passed}/{total})")
