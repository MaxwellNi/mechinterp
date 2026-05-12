from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

from ..schemas import OR_ABSENT, OR_PRESENT, Pair, Scenario


VALUE_TEXT = {
    "unmet_need_to_service": "a service routine for people facing the same recurring need",
    "repeated_frustration_to_workflow_tool": "a workflow aid that reduces the same friction for similar users",
    "resource_mismatch_to_matching_mechanism": "a matching routine that links idle resources with recurring requests",
    "information_asymmetry_to_advisory_service": "an advisory routine that makes hidden options easier to compare",
    "underused_asset_to_shared_access": "a shared-access arrangement for assets that sit idle between requests",
    "repeated_exception_to_new_process": "a reusable process for cases that now appear as exceptions",
    "informal_workaround_to_product_feature": "a product feature shaped by a workaround that many users already share",
    "demand_cluster_to_bundled_offer": "a bundled service path for requests that arrive together",
}

ABSENT_MOVES = {
    "local_fix_only": "The actor schedules a narrow fix for the next handoff and closes each record once the immediate case is resolved.",
    "isolated_complaint": "The actor files each note as a separate service complaint and avoids comparing it with other entries.",
    "policy_enforcement": "The actor checks the existing rule, reminds staff of the rule, and marks compliance as the main response.",
    "communication_only": "The actor rewrites the explanation, sends a clearer notice, and treats the issue as a messaging problem.",
    "blame_or_deflection": "The actor attributes the cases to user error and timing problems, then directs staff to correct each form.",
    "pure_evaluation": "The actor estimates cost, risk, and staffing pressure before any structure is mapped from the signal.",
    "pure_exploitation": "The actor orders a small rollout and assigns tasks, but the vignette never shows a structure being inferred from the signal.",
    "novelty_without_signal": "The actor proposes a fresh idea from personal preference while leaving the observed signal outside the reasoning.",
    "optimism_without_structure": "The actor says the situation looks promising and asks the team to stay upbeat, but no reusable structure is stated.",
    "data_collection_only": "The actor adds fields to the tracking sheet and asks staff to record the entries more consistently.",
    "customer_service_recovery": "The actor offers an apology, adjusts the affected appointment, and compensates the person involved.",
    "technical_debug_only": "The actor treats the issue as a local technical fault and asks support staff to inspect the current setup.",
    "resource_constraint_acceptance": "The actor accepts the shortage as a fixed constraint and tells staff to ration the limited slots.",
    "moral_or_social_concern_only": "The actor describes the cases as a social concern and shares sympathy without forming a value mechanism.",
}


def _humanize(identifier: str) -> str:
    return identifier.replace("_", " ")


def _article(phrase: str) -> str:
    return "an" if phrase[:1].lower() in {"a", "e", "i", "o", "u"} else "a"


def _created_at(seed: int, index: int) -> str:
    second = index % 60
    return f"2026-05-12T00:00:{second:02d}+00:00"


class MockProvider:
    provider_name = "mock"

    def generate_pair(self, factors: Dict[str, Any], config: Dict[str, Any]) -> Pair:
        pair_id = factors["pair_id"]
        actor = _humanize(factors["actor_type"])
        setting = factors["setting"]
        activity = factors["activity"]
        signal = factors["signal"]
        value_mechanism = factors["value_mechanism"]
        failure_mode = factors["failure_mode"]
        subset = factors["subset"]
        seed = int(factors["seed"])
        index = int(factors.get("index", 0))
        created_at = _created_at(seed, index)

        shared = (
            f"At {setting}, {_article(actor)} {actor} tracks {activity} and observes that {signal}. "
            "The same cue appears across several customers, shifts, or use contexts, while staff still handle each case separately."
        )
        if subset == "adversarial_anti_shortcut":
            present_tail = (
                " The actor links the cue to a reusable arrangement among constraints, resources, and timing, without using expansion language. "
                f"That arrangement could support {VALUE_TEXT[value_mechanism]}, and the vignette stops before any evaluation or execution."
            )
            absent_tail = (
                f" {ABSENT_MOVES[failure_mode]} The actor even labels the entries as recurring, but the response keeps them inside the immediate procedure rather than drawing a reusable value mechanism."
            )
        else:
            present_tail = (
                " The actor treats the cue as evidence of a repeatable structure linking similar constraints, resources, and timing. "
                f"That structure could support {VALUE_TEXT[value_mechanism]}, while the vignette stops before any evaluation or execution."
            )
            absent_tail = (
                f" {ABSENT_MOVES[failure_mode]} The response keeps the cue inside the immediate case, so no repeatable value mechanism is drawn from the shared facts."
            )

        present_text = shared + present_tail
        absent_text = shared + absent_tail
        scenario_common = {
            "pair_id": pair_id,
            "domain": factors["domain"],
            "actor_type": factors["actor_type"],
            "setting": setting,
            "activity": activity,
            "signal": signal,
            "register": factors["register"],
            "length_band": factors["length_band"],
            "generator_id": factors["generator_id"],
            "prompt_id": factors["prompt_id"],
            "seed": seed,
            "created_at": created_at,
            "subset": subset,
        }
        present = Scenario(
            scenario_id=f"{pair_id}_present",
            label=OR_PRESENT,
            text=present_text,
            value_mechanism=value_mechanism,
            failure_mode=None,
            template_id=factors["present_template_id"],
            metadata={"provider": self.provider_name, "required_moves": ["observable_signal", "cross_case_generalization", "possible_value_mechanism"]},
            **scenario_common,
        )
        absent = Scenario(
            scenario_id=f"{pair_id}_absent",
            label=OR_ABSENT,
            text=absent_text,
            value_mechanism=None,
            failure_mode=failure_mode,
            template_id=factors["absent_template_id"],
            metadata={"provider": self.provider_name, "failure_mode": failure_mode},
            **scenario_common,
        )
        pair_factors = dict(factors)
        pair_factors.pop("index", None)
        return Pair(
            pair_id=pair_id,
            present=present,
            absent=absent,
            factors=pair_factors,
            generation_metadata={
                "provider": self.provider_name,
                "created_at": created_at,
                "deterministic": True,
                "timestamp_note": "Deterministic timestamp derived from seed/index, not wall time.",
            },
            subset=subset,
        )
