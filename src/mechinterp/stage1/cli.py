from __future__ import annotations

import argparse

from .audit import run_audit
from .diagnostics import run_diagnostics
from .filtering import run_filter
from .generation import run_generate
from .reports import run_report
from .splits import run_splits


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Stage 1 OR stimulus design pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate")
    generate.add_argument("--config", default="configs/stage1_or.yaml")
    generate.add_argument("--provider", default="mock")
    generate.add_argument("--n-pairs", type=int, default=None)
    generate.add_argument("--seed", type=int, default=None)
    generate.add_argument("--output", default=None)
    generate.add_argument("--resume", action="store_true")

    audit = subparsers.add_parser("audit")
    audit.add_argument("--config", default="configs/stage1_or.yaml")
    audit.add_argument("--input", default="data/stage1/raw/pairs.jsonl")
    audit.add_argument("--output", default=None)

    diagnose = subparsers.add_parser("diagnose")
    diagnose.add_argument("--config", default="configs/stage1_or.yaml")
    diagnose.add_argument("--input", default="data/stage1/raw/pairs.jsonl")
    diagnose.add_argument("--audit", default="data/stage1/audited/audit_results.jsonl")
    diagnose.add_argument("--output-dir", default=None)
    diagnose.add_argument("--dataset-version", default="V3_audited++")

    filter_parser = subparsers.add_parser("filter")
    filter_parser.add_argument("--config", default="configs/stage1_or.yaml")
    filter_parser.add_argument("--input", default="data/stage1/raw/pairs.jsonl")
    filter_parser.add_argument("--audit", default="data/stage1/audited/audit_results.jsonl")
    filter_parser.add_argument("--bias", default="data/stage1/diagnostics/pair_bias_scores.jsonl")
    filter_parser.add_argument("--method", choices=["drop", "repair_queue"], default="drop")
    filter_parser.add_argument("--drop-top-fraction", type=float, default=None)
    filter_parser.add_argument("--repair-top-fraction", type=float, default=None)
    filter_parser.add_argument("--output", default=None)

    split = subparsers.add_parser("split")
    split.add_argument("--config", default="configs/stage1_or.yaml")
    split.add_argument("--input", default="data/stage1/filtered/pairs_filtered.jsonl")
    split.add_argument("--output-dir", default=None)

    report = subparsers.add_parser("report")
    report.add_argument("--config", default="configs/stage1_or.yaml")
    report.add_argument("--pairs", default="data/stage1/filtered/pairs_filtered.jsonl")
    report.add_argument("--audit", default="data/stage1/audited/audit_results.jsonl")
    report.add_argument("--diagnostics", default="data/stage1/diagnostics/diagnostic_summary.json")
    report.add_argument("--splits", default="data/stage1/splits/split_summary.json")
    report.add_argument("--output", default="data/stage1/reports/stage1_report.md")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.command == "generate":
        pairs = run_generate(args.config, args.provider, args.n_pairs, args.seed, args.output, args.resume)
        print(f"generated_pairs={len(pairs)}")
    elif args.command == "audit":
        results = run_audit(args.config, args.input, args.output)
        print(f"audited_pairs={len(results)} passed={sum(result.passed for result in results)}")
    elif args.command == "diagnose":
        summary = run_diagnostics(args.config, args.input, args.audit, args.output_dir, args.dataset_version)
        print(f"diagnosed_pairs={summary.get('n_pairs')} output_dir={args.output_dir}")
    elif args.command == "filter":
        report = run_filter(args.config, args.input, args.audit, args.bias, args.output, args.method, args.drop_top_fraction, args.repair_top_fraction)
        print(f"filtered_pairs={report.get('n_pairs_after')} method={args.method}")
    elif args.command == "split":
        summary = run_splits(args.config, args.input, args.output_dir)
        print(f"split_pairs={summary.get('n_pairs')}")
    elif args.command == "report":
        output = run_report(args.config, args.pairs, args.audit, args.diagnostics, args.splits, args.output)
        print(f"report={output}")


if __name__ == "__main__":
    main()
