from __future__ import annotations

import statistics
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from .config import copy_config_snapshot, load_config
from .diagnostics import evaluate_models
from .io import append_run_log, read_audit_results_jsonl, read_json, read_jsonl, read_pairs_jsonl, write_json, write_jsonl, write_pairs_jsonl
from .repair import build_repair_queue
from .schemas import Pair


def _count(values: Sequence[str | None]) -> Dict[str, int]:
    return dict(Counter(str(value) for value in values))


def _balance_counts(pairs: Sequence[Pair]) -> Dict[str, Dict[str, int]]:
    return {
        "domain": _count([pair.present.domain for pair in pairs]),
        "failure_mode": _count([pair.absent.failure_mode for pair in pairs]),
        "present_template_id": _count([pair.present.template_id for pair in pairs]),
        "absent_template_id": _count([pair.absent.template_id for pair in pairs]),
        "generator_id": _count([pair.present.generator_id for pair in pairs]),
        "subset": _count([pair.subset for pair in pairs]),
    }


def _bias_stats(rows: Sequence[Dict[str, Any]], pair_ids: set[str]) -> Dict[str, Any]:
    values = [float(row.get("combined_bias_score", 0.0)) for row in rows if row.get("pair_id") in pair_ids]
    if not values:
        return {"mean": None, "median": None, "max": None}
    return {"mean": statistics.fmean(values), "median": statistics.median(values), "max": max(values)}


def _can_drop_without_empty_group(pair: Pair, remaining: Sequence[Pair]) -> bool:
    after = [candidate for candidate in remaining if candidate.pair_id != pair.pair_id]
    if not after:
        return False
    balances = _balance_counts(after)
    critical = ["domain", "failure_mode", "present_template_id", "absent_template_id", "generator_id"]
    return all(min(balances[name].values(), default=0) >= 1 for name in critical)


def _select_drop_ids(pairs: Sequence[Pair], bias_rows: Sequence[Dict[str, Any]], drop_fraction: float) -> Tuple[set[str], List[str]]:
    target = int(round(len(pairs) * drop_fraction))
    if drop_fraction > 0 and target == 0 and pairs:
        target = 1
    pairs_by_id = {pair.pair_id: pair for pair in pairs}
    remaining = list(pairs)
    drop_ids: set[str] = set()
    warnings: List[str] = []
    for row in sorted(bias_rows, key=lambda item: float(item.get("combined_bias_score", 0.0)), reverse=True):
        if len(drop_ids) >= target:
            break
        pair = pairs_by_id.get(row.get("pair_id"))
        if not pair or pair.pair_id in drop_ids:
            continue
        if _can_drop_without_empty_group(pair, remaining):
            drop_ids.add(pair.pair_id)
            remaining = [candidate for candidate in remaining if candidate.pair_id != pair.pair_id]
        else:
            warnings.append(f"Kept {pair.pair_id} to avoid emptying a balance group.")
    return drop_ids, warnings


def _model_metrics_or_empty(pairs: Sequence[Pair], config: Dict[str, Any], version: str) -> Dict[str, Any]:
    try:
        return evaluate_models(pairs, config, dataset_version=version).get("model_metrics", {})
    except Exception as exc:  # pragma: no cover - defensive report path
        return {"error": str(exc)}


def _write_filter_markdown(report: Dict[str, Any], path: str | Path) -> None:
    lines = [
        "# Stage 1 Filter Report",
        "",
        f"Method: {report.get('method')}",
        f"Pairs before: {report.get('n_pairs_before')}",
        f"Pairs after: {report.get('n_pairs_after')}",
        f"Audit-failed removed: {report.get('audit_failed_removed')}",
        f"High-bias removed: {report.get('bias_removed')}",
        "",
        "## Bias Scores",
        "",
        f"Before: {report.get('bias_before')}",
        f"After: {report.get('bias_after')}",
        "",
        "## Shallow Metrics Before",
        "",
        "```json",
        __import__("json").dumps(report.get("shallow_metrics_before", {}), indent=2, sort_keys=True),
        "```",
        "",
        "## Shallow Metrics After",
        "",
        "```json",
        __import__("json").dumps(report.get("shallow_metrics_after", {}), indent=2, sort_keys=True),
        "```",
        "",
        "## Warnings",
        "",
    ]
    lines.extend([f"- {warning}" for warning in report.get("warnings", [])] or ["- None"])
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_filter(
    config_path: str | Path,
    input_path: str | Path,
    audit_path: str | Path,
    bias_path: str | Path,
    output_path: str | Path | None = None,
    method: str = "drop",
    drop_top_fraction: float | None = None,
    repair_top_fraction: float | None = None,
) -> Dict[str, Any]:
    config = load_config(config_path)
    filtering_config = config.get("filtering", {})
    output_path = output_path or filtering_config.get("output_jsonl", "data/stage1/filtered/pairs_filtered.jsonl")
    drop_top_fraction = float(drop_top_fraction if drop_top_fraction is not None else filtering_config.get("drop_top_fraction", 0.10))
    repair_top_fraction = float(repair_top_fraction if repair_top_fraction is not None else filtering_config.get("repair_top_fraction", 0.10))
    pairs = read_pairs_jsonl(input_path)
    pairs_by_id = {pair.pair_id: pair for pair in pairs}
    audits = {result.pair_id: result for result in read_audit_results_jsonl(audit_path)}
    bias_rows = read_jsonl(bias_path)
    audit_passed = [pair for pair in pairs if audits.get(pair.pair_id) is None or audits[pair.pair_id].passed]
    audit_failed_ids = {pair.pair_id for pair in pairs if pair not in audit_passed}
    warnings: List[str] = []

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if method == "repair_queue":
        limit = int(round(len(pairs) * repair_top_fraction)) or (1 if pairs else 0)
        queue = build_repair_queue(pairs_by_id, sorted(bias_rows, key=lambda row: float(row.get("combined_bias_score", 0.0)), reverse=True), limit)
        write_jsonl(queue, output.parent / "repair_queue.jsonl")
        kept_pairs = audit_passed
        dropped_ids: set[str] = set()
    elif method == "drop":
        drop_ids, drop_warnings = _select_drop_ids(audit_passed, bias_rows, drop_top_fraction)
        warnings.extend(drop_warnings)
        dropped_ids = set(drop_ids) | audit_failed_ids
        kept_pairs = [pair for pair in pairs if pair.pair_id not in dropped_ids]
    else:
        raise ValueError(f"Unknown filter method: {method}")

    write_pairs_jsonl(kept_pairs, output)
    before_ids = {pair.pair_id for pair in pairs}
    after_ids = {pair.pair_id for pair in kept_pairs}
    diagnostic_summary_path = Path(bias_path).parent / "diagnostic_summary.json"
    diagnostic_summary = read_json(diagnostic_summary_path, default={}) or {}
    shallow_before = diagnostic_summary.get("model_metrics") or _model_metrics_or_empty(pairs, config, "V3_before_filter")
    shallow_after = _model_metrics_or_empty(kept_pairs, config, "V5_CAD_filtered")
    report = {
        "method": method,
        "n_pairs_before": len(pairs),
        "n_pairs_after": len(kept_pairs),
        "audit_failed_removed": len(audit_failed_ids),
        "bias_removed": len(dropped_ids - audit_failed_ids),
        "dropped_pair_ids": sorted(dropped_ids),
        "bias_before": _bias_stats(bias_rows, before_ids),
        "bias_after": _bias_stats(bias_rows, after_ids),
        "balance_before": _balance_counts(pairs),
        "balance_after": _balance_counts(kept_pairs),
        "shallow_metrics_before": shallow_before,
        "shallow_metrics_after": shallow_after,
        "warnings": warnings,
    }
    write_json(report, output.parent / "filter_report.json")
    _write_filter_markdown(report, output.parent / "filter_report.md")
    copy_config_snapshot(config_path, output.parent)
    append_run_log({"command": "filter", "method": method, "input": str(input_path), "output": str(output), "n_before": len(pairs), "n_after": len(kept_pairs)})
    return report
