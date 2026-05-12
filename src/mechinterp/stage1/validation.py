from __future__ import annotations

import re
from typing import Any, Dict, List

from .config import flatten_forbidden_lexicon
from .schemas import OR_ABSENT, OR_PRESENT, AuditResult, Pair, Scenario, VALID_LABELS
from .tokenization import jaccard, text_metrics, tokenize


SECONDARY_LEAKAGE_CUES = {
    "presentish": {"across", "basis", "could", "mechanism", "repeatable", "reusable", "structure"},
    "absentish": {"complaint", "fix", "local", "policy", "procedure", "rule"},
}


def find_forbidden_hits(text: str, terms: List[str]) -> List[Dict[str, Any]]:
    hits: List[Dict[str, Any]] = []
    for term in terms:
        escaped = re.escape(term.lower()).replace(r"\ ", r"\s+")
        pattern = re.compile(rf"(?<![a-z]){escaped}(?![a-z])", flags=re.IGNORECASE)
        for match in pattern.finditer(text or ""):
            hits.append({"term": term, "start": match.start(), "end": match.end()})
    return hits


def _validate_scenario(scenario: Scenario, config: Dict[str, Any], role: str) -> tuple[List[str], List[str], Dict[str, Any]]:
    constraints = config.get("constraints", {})
    errors: List[str] = []
    warnings: List[str] = []
    metrics = text_metrics(scenario.text)
    forbidden_terms = flatten_forbidden_lexicon(config)
    forbidden_hits = find_forbidden_hits(scenario.text, forbidden_terms)
    metrics["forbidden_hits"] = forbidden_hits
    tokens = tokenize(scenario.text)
    secondary_hits = sorted({token for token in tokens for cues in SECONDARY_LEAKAGE_CUES.values() if token in cues})
    metrics["secondary_leakage_hits"] = secondary_hits

    if scenario.label not in VALID_LABELS:
        errors.append(f"{role}: invalid label {scenario.label!r}")
    if not scenario.text.strip():
        errors.append(f"{role}: empty text")
    if metrics["token_count"] < constraints.get("min_tokens", 0):
        errors.append(f"{role}: token_count {metrics['token_count']} below min_tokens {constraints.get('min_tokens')}")
    if metrics["token_count"] > constraints.get("max_tokens", 10**9):
        errors.append(f"{role}: token_count {metrics['token_count']} above max_tokens {constraints.get('max_tokens')}")
    if constraints.get("require_terminal_punctuation", False) and not metrics.get("terminal_punctuation"):
        errors.append(f"{role}: missing terminal punctuation")
    if constraints.get("forbid_first_person", False) and metrics.get("first_person_count", 0):
        errors.append(f"{role}: first-person pronoun hits {metrics.get('first_person_hits')}")
    if forbidden_hits:
        message = f"{role}: forbidden lexicon hits {forbidden_hits}"
        if config.get("auditing", {}).get("fail_on_forbidden", True):
            errors.append(message)
        else:
            warnings.append(message)
    if len(secondary_hits) >= 4:
        warnings.append(f"{role}: multiple secondary leakage cues {secondary_hits}")
    for slot in ["domain", "actor_type", "setting", "activity", "signal"]:
        if not getattr(scenario, slot):
            errors.append(f"{role}: missing semantic slot {slot}")
    return errors, warnings, metrics


def validate_pair(pair: Pair, config: Dict[str, Any], batch_metrics: Dict[str, Any] | None = None) -> AuditResult:
    errors: List[str] = []
    warnings: List[str] = []
    present_errors, present_warnings, present_metrics = _validate_scenario(pair.present, config, "present")
    absent_errors, absent_warnings, absent_metrics = _validate_scenario(pair.absent, config, "absent")
    errors.extend(present_errors + absent_errors)
    warnings.extend(present_warnings + absent_warnings)

    if pair.present.label != OR_PRESENT:
        errors.append("present: label must be OR_PRESENT")
    if pair.absent.label != OR_ABSENT:
        errors.append("absent: label must be OR_ABSENT")
    if pair.present.pair_id != pair.pair_id or pair.absent.pair_id != pair.pair_id:
        errors.append("pair_id mismatch between pair and scenarios")

    required_same = config.get("constraints", {}).get("require_same_pair_factors", [])
    for field_name in required_same:
        left = getattr(pair.present, field_name)
        right = getattr(pair.absent, field_name)
        if left != right:
            errors.append(f"pair factor mismatch for {field_name}: {left!r} != {right!r}")

    present_tokens = present_metrics.get("token_count", 0)
    absent_tokens = absent_metrics.get("token_count", 0)
    length_ratio = present_tokens / absent_tokens if absent_tokens else 0.0
    pair_jaccard = jaccard(pair.present.text, pair.absent.text)
    pair_metrics: Dict[str, Any] = {
        "length_ratio": round(length_ratio, 4),
        "jaccard": round(pair_jaccard, 4),
        "shared_factor_fields": required_same,
    }
    constraints = config.get("constraints", {})
    if length_ratio < constraints.get("length_ratio_min", 0.0) or length_ratio > constraints.get("length_ratio_max", 10**9):
        errors.append(f"pair: length_ratio {length_ratio:.4f} outside configured bounds")
    if pair_jaccard < constraints.get("jaccard_min", 0.0) or pair_jaccard > constraints.get("jaccard_max", 1.0):
        errors.append(f"pair: jaccard {pair_jaccard:.4f} outside configured bounds")
    if not pair.present.value_mechanism:
        errors.append("present: value_mechanism is required")
    if not pair.absent.failure_mode:
        errors.append("absent: failure_mode is required")

    return AuditResult(
        pair_id=pair.pair_id,
        passed=not errors,
        errors=errors,
        warnings=warnings,
        present_metrics=present_metrics,
        absent_metrics=absent_metrics,
        pair_metrics=pair_metrics,
        batch_metrics=batch_metrics or {},
    )
