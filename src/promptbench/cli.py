from __future__ import annotations

import argparse
from promptbench.runs.run_benchmark import run_benchmark
from promptbench.compare.compare_runs import compare_runs
from dotenv import load_dotenv

load_dotenv()

def main() -> None:
    ap = argparse.ArgumentParser(prog="promptbench")
    sub = ap.add_subparsers(dest="cmd", required=True)

    runp = sub.add_parser("run", help="Run a benchmark")
    runp.add_argument("--provider", required=True, choices=["fixture", "gemini"])
    runp.add_argument("--dataset", required=True)
    runp.add_argument("--schema", required=True)
    runp.add_argument("--prompt", required=True)
    runp.add_argument("--out", required=True)
    runp.add_argument("--threshold", type=float, default=0.85)
    runp.add_argument("--model", default="gemini-2.5-flash")
    runp.add_argument("--temperature", type=float, default=0.0)
    runp.add_argument("--max-output-tokens", type=int, default=1024)
    runp.add_argument("--no-structured", action="store_true")

    comp = sub.add_parser("compare", help="Compare two run result files")
    comp.add_argument("--baseline", required=True)
    comp.add_argument("--candidate", required=True)
    comp.add_argument("--out", required=True)

    args = ap.parse_args()

    if args.cmd == "run":
        run_benchmark(
            provider=args.provider,
            dataset_path=args.dataset,
            schema_path=args.schema,
            prompt_path=args.prompt,
            out_path=args.out,
            threshold=args.threshold,
            model=args.model,
            temperature=args.temperature,
            max_output_tokens=args.max_output_tokens,
            use_structured_output=(not args.no_structured),
        )

    elif args.cmd == "compare":
        compare_runs(args.baseline, args.candidate, args.out)


if __name__ == "__main__":
    main()
