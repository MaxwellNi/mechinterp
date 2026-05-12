from __future__ import annotations

import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import sklearn

from mechinterp import __version__

from .config import copy_config_snapshot, failure_mode_ids, flatten_forbidden_lexicon, load_config
from .diagnostics import evaluate_models
from .io import append_run_log, read_audit_results_jsonl, read_json, read_pairs_jsonl


ABLATION_LADDER = [
    ("V0", "naive", "Direct generation without strong controls"),
    ("V1", "rule-controlled", "Forbidden words plus length and Jaccard rules"),
    ("V2", "factorized", "Factors sampled before text generation"),
    ("V3", "audited++", "Shared validation plus multi-level audit reports"),
    ("V4", "adversarial", "Anti-shortcut and concept-boundary subsets"),
    ("V5", "CAD-filtered/repaired", "High-bias pairs dropped or queued for minimal repair"),
]


def _fmt_metrics(metrics: Dict[str, Any]) -> str:
    if not metrics:
        return "No metrics available."
    lines = []
    for name, row in metrics.items():
        if not isinstance(row, dict):
            continue
        lines.append(f"- {name}: accuracy={row.get('accuracy')}, auc={row.get('auc')}, f1={row.get('f1')}")
    return "\n".join(lines) or "No metrics available."


def run_report(
    config_path: str | Path,
    pairs_path: str | Path = "data/stage1/filtered/pairs_filtered.jsonl",
    audit_path: str | Path = "data/stage1/audited/audit_results.jsonl",
    diagnostics_path: str | Path = "data/stage1/diagnostics/diagnostic_summary.json",
    splits_path: str | Path = "data/stage1/splits/split_summary.json",
    output_path: str | Path = "data/stage1/reports/stage1_report.md",
) -> Path:
    config = load_config(config_path)
    pairs = read_pairs_jsonl(pairs_path)
    audits = read_audit_results_jsonl(audit_path)
    diagnostics = read_json(diagnostics_path, default={}) or {}
    splits = read_json(splits_path, default={}) or {}
    filter_report = read_json(Path(pairs_path).parent / "filter_report.json", default={}) or {}
    current_metrics = evaluate_models(pairs, config, dataset_version="V5_report_current").get("model_metrics", {}) if pairs else {}
    pass_count = sum(result.passed for result in audits)
    pass_rate = pass_count / len(audits) if audits else 0.0
    lines = [
        "# Stage 1 OR Stimulus Design Report",
        "",
        f"Generated at: {datetime.now(timezone.utc).isoformat()}",
        f"Package version: {__version__}",
        f"Python version: {platform.python_version()}",
        f"scikit-learn version: {sklearn.__version__}",
        "",
        "## Purpose",
        "",
        "This dataset supports Stage 1 of the OR mechanistic interpretability pipeline: constructing matched OR_PRESENT vs OR_ABSENT stimulus pairs while auditing shortcut cues before activation extraction.",
        "",
        "## OR Definition",
        "",
        config.get("or_definition", {}).get("positive_definition", ""),
        "",
        "Positive examples require an actor, an observed signal, a noticed generalizable structure, and a possible value-generating basis. Negative examples may include problems, evaluation, action, optimism, or service recovery, but they do not connect the signal to such a structure.",
        "",
        "## Generation",
        "",
        f"Provider default: {config.get('generation', {}).get('provider')}",
        f"Generator IDs: {', '.join(config.get('generation', {}).get('generator_ids', []))}",
        f"Prompt IDs: {', '.join(config.get('generation', {}).get('prompt_templates', []))}",
        f"Filtered pairs in this report: {len(pairs)}",
        "",
        "## Forbidden Lexicon",
        "",
        ", ".join(flatten_forbidden_lexicon(config)),
        "",
        "## Failure Modes",
        "",
        ", ".join(failure_mode_ids(config)),
        "",
        "## Audit",
        "",
        f"Audit pass rate on audited input: {pass_rate:.4f} ({pass_count}/{len(audits) if audits else 0})",
        "Hard failures include forbidden lexicon hits, pair-factor mismatch, illegal labels, empty or out-of-range text, Jaccard violations, length-ratio violations, and first-person pronouns when forbidden.",
        "",
        "## Shallow Diagnostics Before Filtering",
        "",
        _fmt_metrics(diagnostics.get("model_metrics", {})),
        "",
        "## Shallow Diagnostics After Filtering",
        "",
        _fmt_metrics(current_metrics),
        "",
        "## Filtering",
        "",
        f"Pairs before: {filter_report.get('n_pairs_before')}",
        f"Pairs after: {filter_report.get('n_pairs_after')}",
        f"Bias before: {filter_report.get('bias_before')}",
        f"Bias after: {filter_report.get('bias_after')}",
        "",
        "## Splits",
        "",
        f"Split pair count: {splits.get('n_pairs')}",
        f"Leakage checks: {splits.get('splits', {})}",
        "",
        "## Ablation Ladder Support",
        "",
    ]
    for version, name, description in ABLATION_LADDER:
        lines.append(f"- {version} {name}: {description}")
    lines.extend(
        [
            "",
            "## Intended Downstream MI Use",
            "",
            "The pair metadata, diagnostic scores, and split assignments are intended for activation extraction, direction stability checks, SAE feature triage, and later steering selectivity tests.",
            "",
            "## Limitations",
            "",
            "No human construct-validity labels are included by default. LLM or mechanical self-audits are only prescreening evidence. This dataset is not intended for human opportunity evaluation, entrepreneurship advice, investment decisions, or operational recommendations.",
        ]
    )
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    copy_config_snapshot(config_path, output.parent)
    append_run_log({"command": "report", "pairs": str(pairs_path), "output": str(output), "n_pairs": len(pairs)})
    return output
