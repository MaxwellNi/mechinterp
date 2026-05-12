from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
from typing import Any, Dict, List, Optional, Tuple


OR_PRESENT = "OR_PRESENT"
OR_ABSENT = "OR_ABSENT"
VALID_LABELS = {OR_PRESENT, OR_ABSENT}


@dataclass
class Scenario:
    scenario_id: str
    pair_id: str
    label: str
    text: str
    domain: str
    actor_type: str
    setting: str
    activity: str
    signal: str
    value_mechanism: Optional[str]
    failure_mode: Optional[str]
    template_id: str
    register: str
    length_band: str
    generator_id: str
    prompt_id: str
    seed: int
    created_at: str
    subset: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Pair:
    pair_id: str
    present: Scenario
    absent: Scenario
    factors: Dict[str, Any]
    generation_metadata: Dict[str, Any]
    subset: str
    audit_summary: Optional[Dict[str, Any]] = None
    diagnostic_summary: Optional[Dict[str, Any]] = None
    split_assignments: Optional[Dict[str, str]] = None


@dataclass
class AuditResult:
    pair_id: str
    passed: bool
    errors: List[str]
    warnings: List[str]
    present_metrics: Dict[str, Any]
    absent_metrics: Dict[str, Any]
    pair_metrics: Dict[str, Any]
    batch_metrics: Dict[str, Any]


@dataclass
class DiagnosticResult:
    dataset_version: str
    model_name: str
    split_name: str
    accuracy: float
    auc: Optional[float]
    f1: Optional[float]
    top_positive_features: List[Tuple[str, float]]
    top_negative_features: List[Tuple[str, float]]
    pair_scores: Dict[str, Dict[str, float]]
    config: Dict[str, Any]


def to_dict(value: Any) -> Dict[str, Any]:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, dict):
        return value
    raise TypeError(f"Cannot serialize object of type {type(value)!r}")


def scenario_from_dict(data: Dict[str, Any]) -> Scenario:
    payload = dict(data)
    payload.setdefault("subset", payload.get("metadata", {}).get("subset", "core_matched_pairs"))
    payload.setdefault("metadata", {})
    return Scenario(**payload)


def pair_from_dict(data: Dict[str, Any]) -> Pair:
    payload = dict(data)
    payload["present"] = scenario_from_dict(payload["present"])
    payload["absent"] = scenario_from_dict(payload["absent"])
    payload.setdefault("subset", payload.get("factors", {}).get("subset", "core_matched_pairs"))
    payload.setdefault("audit_summary", None)
    payload.setdefault("diagnostic_summary", None)
    payload.setdefault("split_assignments", None)
    return Pair(**payload)


def audit_result_from_dict(data: Dict[str, Any]) -> AuditResult:
    return AuditResult(**data)
