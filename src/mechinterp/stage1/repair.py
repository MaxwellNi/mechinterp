from __future__ import annotations

from typing import Any, Dict, List

from .schemas import Pair


def build_repair_queue(pairs_by_id: Dict[str, Pair], bias_rows: List[Dict[str, Any]], limit: int) -> List[Dict[str, Any]]:
    queue: List[Dict[str, Any]] = []
    for row in bias_rows[:limit]:
        pair = pairs_by_id.get(row["pair_id"])
        if not pair:
            continue
        token_hint = "unknown"
        contributions = row.get("top_token_contributions_absent") or row.get("top_token_contributions_present") or []
        if contributions:
            token_hint = contributions[0].get("feature", "unknown")
        queue.append(
            {
                "pair_id": pair.pair_id,
                "issue": f"Shallow diagnostic cue '{token_hint}' is associated with combined_bias_score={row.get('combined_bias_score', 0):.4f}.",
                "bias_features": {
                    "combined_bias_score": row.get("combined_bias_score"),
                    "lexical_bias_score": row.get("lexical_bias_score"),
                    "style_bias_score": row.get("style_bias_score"),
                    "top_token_contributions_present": row.get("top_token_contributions_present", []),
                    "top_token_contributions_absent": row.get("top_token_contributions_absent", []),
                    "style_feature_contributions": row.get("style_feature_contributions", []),
                },
                "present_text": pair.present.text,
                "absent_text": pair.absent.text,
                "repair_instruction": (
                    "Rewrite the smallest necessary span to reduce the listed shallow cue while preserving the same actor, setting, "
                    "activity, signal, domain, pair label, and failure mode. Do not add OR-present recognition to the OR_ABSENT text. "
                    "Keep both texts inside the configured token range and maintain pair-level Jaccard and length-ratio bounds."
                ),
            }
        )
    return queue
