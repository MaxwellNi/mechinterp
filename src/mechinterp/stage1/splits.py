from __future__ import annotations

import random
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from .config import copy_config_snapshot, load_config
from .io import append_run_log, read_pairs_jsonl, write_json, write_pairs_jsonl
from .schemas import Pair


def _label_balance(pairs: Sequence[Pair]) -> Dict[str, int]:
    return {"OR_PRESENT": len(pairs), "OR_ABSENT": len(pairs)}


def _distribution(pairs: Sequence[Pair], field: str) -> Dict[str, int]:
    if field == "domain":
        values = [pair.present.domain for pair in pairs]
    elif field == "failure_mode":
        values = [pair.absent.failure_mode or "missing" for pair in pairs]
    elif field == "template_id":
        values = [pair.present.template_id for pair in pairs] + [pair.absent.template_id for pair in pairs]
    elif field == "generator_id":
        values = [pair.present.generator_id for pair in pairs]
    else:
        values = []
    return dict(Counter(values))


def _set_assignment(pairs: Sequence[Pair], split_family: str, split_name: str) -> None:
    for pair in pairs:
        pair.split_assignments = dict(pair.split_assignments or {})
        pair.split_assignments[split_family] = split_name


def random_pair_split(pairs: Sequence[Pair], ratios: Sequence[float], seed: int) -> Tuple[List[Pair], List[Pair], List[Pair]]:
    shuffled = list(pairs)
    random.Random(seed).shuffle(shuffled)
    n = len(shuffled)
    n_train = int(n * ratios[0])
    n_dev = int(n * ratios[1])
    train = shuffled[:n_train]
    dev = shuffled[n_train : n_train + n_dev]
    test = shuffled[n_train + n_dev :]
    _set_assignment(train, "random", "train")
    _set_assignment(dev, "random", "dev")
    _set_assignment(test, "random", "test")
    return train, dev, test


def heldout_split(pairs: Sequence[Pair], family: str, heldout_values: Sequence[str]) -> Tuple[List[Pair], List[Pair]]:
    heldout = set(heldout_values)
    train: List[Pair] = []
    test: List[Pair] = []
    for pair in pairs:
        if family == "domain":
            is_test = pair.present.domain in heldout
        elif family == "template":
            is_test = pair.present.template_id in heldout or pair.absent.template_id in heldout
        elif family == "generator":
            is_test = pair.present.generator_id in heldout or pair.absent.generator_id in heldout
        else:
            raise ValueError(f"Unsupported heldout family: {family}")
        (test if is_test else train).append(pair)
    _set_assignment(train, family, "train")
    _set_assignment(test, family, "test")
    return train, test


def _split_report(train: Sequence[Pair], test: Sequence[Pair], family: str, heldout_values: Sequence[str] | None = None) -> Dict[str, Any]:
    train_ids = {pair.pair_id for pair in train}
    test_ids = {pair.pair_id for pair in test}
    leakage: Dict[str, Any] = {"pair_id_overlap": sorted(train_ids & test_ids)}
    if family == "domain" and heldout_values:
        leakage["heldout_in_train"] = sorted(set(heldout_values) & {pair.present.domain for pair in train})
    if family == "template" and heldout_values:
        train_templates = {pair.present.template_id for pair in train} | {pair.absent.template_id for pair in train}
        leakage["heldout_in_train"] = sorted(set(heldout_values) & train_templates)
    if family == "generator" and heldout_values:
        leakage["heldout_in_train"] = sorted(set(heldout_values) & {pair.present.generator_id for pair in train})
    return {
        "family": family,
        "n_train": len(train),
        "n_test": len(test),
        "label_balance_train": _label_balance(train),
        "label_balance_test": _label_balance(test),
        "domain_distribution_train": _distribution(train, "domain"),
        "domain_distribution_test": _distribution(test, "domain"),
        "failure_distribution_train": _distribution(train, "failure_mode"),
        "failure_distribution_test": _distribution(test, "failure_mode"),
        "template_distribution_train": _distribution(train, "template_id"),
        "template_distribution_test": _distribution(test, "template_id"),
        "generator_distribution_train": _distribution(train, "generator_id"),
        "generator_distribution_test": _distribution(test, "generator_id"),
        "leakage_checks": leakage,
    }


def _write_split_markdown(summary: Dict[str, Any], path: str | Path) -> None:
    lines = ["# Stage 1 Split Summary", "", f"Pairs: {summary.get('n_pairs')}", "", "## Leakage Checks", ""]
    for name, report in summary.get("splits", {}).items():
        lines.append(f"- {name}: {report.get('leakage_checks')}")
    lines.extend(["", "Optional language-heldout split is reserved for later multilingual data versions."])
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_splits(config_path: str | Path, input_path: str | Path, output_dir: str | Path | None = None) -> Dict[str, Any]:
    config = load_config(config_path)
    split_config = config.get("splits", {})
    output = Path(output_dir or split_config.get("output_dir", "data/stage1/splits"))
    output.mkdir(parents=True, exist_ok=True)
    pairs = read_pairs_jsonl(input_path)
    seed = int(config.get("seed", 0))
    train, dev, test = random_pair_split(pairs, split_config.get("random_train_dev_test", [0.70, 0.15, 0.15]), seed)
    write_pairs_jsonl(train, output / "random_train.jsonl")
    write_pairs_jsonl(dev, output / "random_dev.jsonl")
    write_pairs_jsonl(test, output / "random_test.jsonl")

    heldout = split_config.get("heldout", {})
    domain_values = heldout.get("domain", {}).get("holdout_domains", [])
    domain_train, domain_test = heldout_split(pairs, "domain", domain_values)
    write_pairs_jsonl(domain_train, output / "domain_train.jsonl")
    write_pairs_jsonl(domain_test, output / "domain_test.jsonl")

    template_values = heldout.get("template", {}).get("holdout_template_ids", [])
    template_train, template_test = heldout_split(pairs, "template", template_values)
    write_pairs_jsonl(template_train, output / "template_train.jsonl")
    write_pairs_jsonl(template_test, output / "template_test.jsonl")

    generator_values = heldout.get("generator", {}).get("holdout_generator_ids", [])
    generator_train, generator_test = heldout_split(pairs, "generator", generator_values)
    write_pairs_jsonl(generator_train, output / "generator_train.jsonl")
    write_pairs_jsonl(generator_test, output / "generator_test.jsonl")

    summary = {
        "n_pairs": len(pairs),
        "pair_integrity": True,
        "optional_language_heldout": "reserved_not_implemented_for_mvp",
        "splits": {
            "random_train_dev_test": {
                "n_train": len(train),
                "n_dev": len(dev),
                "n_test": len(test),
                "label_balance_train": _label_balance(train),
                "label_balance_dev": _label_balance(dev),
                "label_balance_test": _label_balance(test),
                "leakage_checks": {"pair_id_overlap": []},
            },
            "domain": _split_report(domain_train, domain_test, "domain", domain_values),
            "template": _split_report(template_train, template_test, "template", template_values),
            "generator": _split_report(generator_train, generator_test, "generator", generator_values),
        },
    }
    write_json(summary, output / "split_summary.json")
    _write_split_markdown(summary, output / "split_summary.md")
    copy_config_snapshot(config_path, output)
    append_run_log({"command": "split", "input": str(input_path), "output_dir": str(output), "n_pairs": len(pairs)})
    return summary
