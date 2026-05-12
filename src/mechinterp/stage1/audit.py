from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List

from .config import copy_config_snapshot, load_config
from .io import append_run_log, read_pairs_jsonl, write_json, write_jsonl
from .schemas import AuditResult, Pair
from .tokenization import tokenize
from .validation import validate_pair


def _nested_increment(table: Dict[str, Dict[str, int]], row: str, col: str) -> None:
    table.setdefault(row, {})
    table[row][col] = table[row].get(col, 0) + 1


def _first_sentence(text: str) -> str:
    stripped = (text or "").strip()
    for marker in [".", "!", "?"]:
        if marker in stripped:
            return stripped.split(marker, 1)[0] + marker
    return stripped


def compute_batch_metrics(pairs: Iterable[Pair]) -> Dict[str, Any]:
    pairs = list(pairs)
    domain_failure: Dict[str, Dict[str, int]] = {}
    template_label: Dict[str, Dict[str, int]] = {}
    generator_label: Dict[str, Dict[str, int]] = {}
    prompt_label: Dict[str, Dict[str, int]] = {}
    domain_counts: Counter[str] = Counter()
    failure_counts: Counter[str] = Counter()
    opening_counts: Counter[str] = Counter()
    label_tokens = {"OR_PRESENT": Counter(), "OR_ABSENT": Counter()}

    for pair in pairs:
        domain_counts[pair.present.domain] += 1
        failure_counts[pair.absent.failure_mode or "missing"] += 1
        _nested_increment(domain_failure, pair.present.domain, pair.absent.failure_mode or "missing")
        for scenario in [pair.present, pair.absent]:
            _nested_increment(template_label, scenario.template_id, scenario.label)
            _nested_increment(generator_label, scenario.generator_id, scenario.label)
            _nested_increment(prompt_label, scenario.prompt_id, scenario.label)
            opening_counts[_first_sentence(scenario.text)] += 1
            label_tokens[scenario.label].update(tokenize(scenario.text))

    vocabulary = set(label_tokens["OR_PRESENT"]) | set(label_tokens["OR_ABSENT"])
    token_imbalance = []
    total_present = sum(label_tokens["OR_PRESENT"].values()) or 1
    total_absent = sum(label_tokens["OR_ABSENT"].values()) or 1
    for token in vocabulary:
        p_freq = label_tokens["OR_PRESENT"][token] / total_present
        a_freq = label_tokens["OR_ABSENT"][token] / total_absent
        token_imbalance.append({"token": token, "present_count": label_tokens["OR_PRESENT"][token], "absent_count": label_tokens["OR_ABSENT"][token], "imbalance": round(abs(p_freq - a_freq), 6)})
    token_imbalance.sort(key=lambda row: (row["imbalance"], row["present_count"] + row["absent_count"]), reverse=True)
    exclusive = [row for row in token_imbalance if (row["present_count"] == 0 or row["absent_count"] == 0) and row["present_count"] + row["absent_count"] >= 2]
    repeated_openings = {opening: count for opening, count in opening_counts.items() if count > 1}
    return {
        "n_pairs": len(pairs),
        "domain_counts": dict(domain_counts),
        "failure_mode_counts": dict(failure_counts),
        "domain_x_failure_mode": domain_failure,
        "template_x_label": template_label,
        "generator_x_label": generator_label,
        "prompt_x_label": prompt_label,
        "opening_reuse": repeated_openings,
        "top_token_imbalance": token_imbalance[:50],
        "label_exclusive_tokens": exclusive[:50],
    }


def audit_pairs(pairs: List[Pair], config: Dict[str, Any]) -> List[AuditResult]:
    batch_metrics = compute_batch_metrics(pairs) if config.get("auditing", {}).get("compute_batch_metrics", True) else {}
    results = [validate_pair(pair, config, batch_metrics=batch_metrics) for pair in pairs]
    max_reused = config.get("constraints", {}).get("max_reused_opening_per_batch")
    if max_reused is not None:
        reused = {opening: count for opening, count in batch_metrics.get("opening_reuse", {}).items() if count > max_reused}
        if reused:
            for result in results:
                result.warnings.append(f"batch: opening sentence reuse exceeds limit for {len(reused)} openings")
    return results


def summarize_audit(results: List[AuditResult], batch_metrics: Dict[str, Any]) -> Dict[str, Any]:
    passed = sum(result.passed for result in results)
    total = len(results)
    errors = Counter(error.split(":", 1)[0] for result in results for error in result.errors)
    warnings = Counter(warning.split(":", 1)[0] for result in results for warning in result.warnings)
    return {
        "n_pairs": total,
        "passed_pairs": passed,
        "failed_pairs": total - passed,
        "pass_rate": round(passed / total, 4) if total else 0.0,
        "error_prefix_counts": dict(errors),
        "warning_prefix_counts": dict(warnings),
        "batch_metrics": batch_metrics,
    }


def write_audit_markdown(summary: Dict[str, Any], path: str | Path) -> None:
    lines = [
        "# Stage 1 Audit Summary",
        "",
        f"Pairs: {summary['n_pairs']}",
        f"Passed: {summary['passed_pairs']}",
        f"Failed: {summary['failed_pairs']}",
        f"Pass rate: {summary['pass_rate']}",
        "",
        "## Contingency Tables",
        "",
        "### Domain x Failure Mode",
        "",
        "```json",
    ]
    import json

    lines.append(json.dumps(summary.get("batch_metrics", {}).get("domain_x_failure_mode", {}), indent=2, sort_keys=True))
    lines.extend(["```", "", "### Template x Label", "", "```json"])
    lines.append(json.dumps(summary.get("batch_metrics", {}).get("template_x_label", {}), indent=2, sort_keys=True))
    lines.extend(["```", "", "## Top Token Imbalance", ""])
    for row in summary.get("batch_metrics", {}).get("top_token_imbalance", [])[:20]:
        lines.append(f"- {row['token']}: present={row['present_count']}, absent={row['absent_count']}, imbalance={row['imbalance']}")
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_audit(config_path: str | Path, input_path: str | Path, output_path: str | Path | None = None) -> List[AuditResult]:
    config = load_config(config_path)
    output_path = output_path or config.get("auditing", {}).get("output_jsonl", "data/stage1/audited/audit_results.jsonl")
    pairs = read_pairs_jsonl(input_path)
    results = audit_pairs(pairs, config)
    write_jsonl(results, output_path)
    batch_metrics = results[0].batch_metrics if results else compute_batch_metrics([])
    summary = summarize_audit(results, batch_metrics)
    output_dir = Path(output_path).parent
    write_json(summary, output_dir / "audit_summary.json")
    write_audit_markdown(summary, output_dir / "audit_summary.md")
    copy_config_snapshot(config_path, output_dir)
    append_run_log({"command": "audit", "input": str(input_path), "output": str(output_path), "n_pairs": len(pairs), "pass_rate": summary["pass_rate"]})
    return results
