from __future__ import annotations

import random
from typing import Any, Dict, List

from .config import failure_mode_ids, template_ids


DOMAIN_BANK: Dict[str, Dict[str, List[str]]] = {
    "retail_service": {
        "settings": ["a neighborhood pharmacy counter", "a small appliance repair desk"],
        "activities": ["handling service requests", "reviewing checkout questions"],
        "signals": ["customers ask for help comparing similar options", "return visits cluster around the same setup confusion"],
    },
    "healthcare_operations": {
        "settings": ["a walk-in clinic intake desk", "a community health scheduling office"],
        "activities": ["coordinating appointments", "triaging intake forms"],
        "signals": ["patients miss follow-up steps after similar instructions", "families keep asking for the same coordination help"],
    },
    "education_training": {
        "settings": ["an evening adult learning program", "a school tutoring center"],
        "activities": ["arranging class support", "reviewing learner progress notes"],
        "signals": ["learners use the same workaround to share practice time", "parents repeat the same scheduling constraint"],
    },
    "logistics": {
        "settings": ["a regional delivery dispatch room", "a warehouse routing desk"],
        "activities": ["assigning delivery routes", "reviewing exception tickets"],
        "signals": ["drivers reroute around the same bottleneck", "pickup delays cluster around similar timing conflicts"],
    },
    "public_services": {
        "settings": ["a city permit service desk", "a public library help counter"],
        "activities": ["answering resident requests", "reviewing service forms"],
        "signals": ["residents bring the same missing paperwork question", "visitors ask for help connecting related services"],
    },
    "hospitality": {
        "settings": ["a hotel front desk", "a conference venue operations room"],
        "activities": ["handling guest requests", "coordinating event check-ins"],
        "signals": ["guests improvise the same late-arrival workaround", "groups request similar bundled arrangements"],
    },
    "nonprofit_community": {
        "settings": ["a neighborhood food pantry", "a volunteer coordination office"],
        "activities": ["matching volunteers with requests", "tracking community support needs"],
        "signals": ["donated items sit unused while nearby requests repeat", "volunteers keep swapping shifts through informal messages"],
    },
    "workplace_tools": {
        "settings": ["an internal help desk", "a product support channel"],
        "activities": ["reviewing tool tickets", "supporting team workflows"],
        "signals": ["teams copy the same spreadsheet workaround", "users ask for the same handoff view"],
    },
    "agriculture_food": {
        "settings": ["a regional farm cooperative office", "a food hub planning room"],
        "activities": ["coordinating crop pickups", "reviewing producer requests"],
        "signals": ["small growers ask for similar cold storage timing", "buyers request mixed orders that follow the same rhythm"],
    },
    "local_media": {
        "settings": ["a community newsroom", "a local events newsletter desk"],
        "activities": ["reviewing reader submissions", "planning neighborhood coverage"],
        "signals": ["readers ask for the same practical guide in different areas", "organizers send overlapping event updates"],
    },
    "home_services": {
        "settings": ["a home repair scheduling office", "a residential cleaning service desk"],
        "activities": ["reviewing service calls", "coordinating crew visits"],
        "signals": ["households request the same preparation checklist", "crews report similar repeat visits after small tasks"],
    },
    "climate_adaptation": {
        "settings": ["a coastal resilience planning office", "a municipal heat-response team"],
        "activities": ["tracking resident adaptation requests", "coordinating emergency support"],
        "signals": ["residents ask for similar cooling arrangements", "neighborhoods reuse the same flood preparation workaround"],
    },
}

DOMAIN_ACTORS = {
    "retail_service": "store_manager",
    "healthcare_operations": "clinic_coordinator",
    "education_training": "teacher",
    "logistics": "dispatch_planner",
    "public_services": "librarian",
    "hospitality": "operations_analyst",
    "nonprofit_community": "community_worker",
    "workplace_tools": "product_manager",
    "agriculture_food": "operations_analyst",
    "local_media": "community_worker",
    "home_services": "technician",
    "climate_adaptation": "community_worker",
}

SUBSETS = [
    "core_matched_pairs",
    "adversarial_anti_shortcut",
    "domain_heldout_generalization",
    "concept_boundary",
]
BOUNDARY_FAILURE_MODES = {
    "pure_evaluation",
    "pure_exploitation",
    "novelty_without_signal",
    "optimism_without_structure",
    "moral_or_social_concern_only",
}


def _pick(items: List[str], index: int, seed: int, salt: int = 0) -> str:
    if not items:
        raise ValueError("Cannot sample from an empty factor list")
    rng = random.Random(seed + 1009 * index + salt)
    return items[(index + rng.randrange(len(items))) % len(items)]


def _subset_for(domain: str, failure_mode: str, index: int, config: Dict[str, Any]) -> str:
    holdout_domains = set(config.get("splits", {}).get("heldout", {}).get("domain", {}).get("holdout_domains", []))
    if domain in holdout_domains:
        return "domain_heldout_generalization"
    if failure_mode in BOUNDARY_FAILURE_MODES:
        return "concept_boundary"
    if index % 4 == 1:
        return "adversarial_anti_shortcut"
    return "core_matched_pairs"


def sample_factor(index: int, config: Dict[str, Any], seed: int | None = None) -> Dict[str, Any]:
    seed = int(config.get("seed", 0) if seed is None else seed)
    factors = config.get("factors", {})
    domains = list(factors.get("domains", []))
    actors = list(factors.get("actor_types", []))
    mechanisms = list(factors.get("value_mechanisms", []))
    registers = list(factors.get("registers", []))
    length_bands = list(factors.get("length_bands", {}).keys())
    failures = failure_mode_ids(config)
    present_templates = template_ids(config, "present")
    absent_templates = template_ids(config, "absent")
    generator_ids = list(config.get("generation", {}).get("generator_ids", ["mock_rule_based_v1"]))
    prompt_ids = list(config.get("generation", {}).get("prompt_templates", ["factorized_pair_prompt_v1"]))

    domain = domains[index % len(domains)]
    domain_bank = DOMAIN_BANK.get(domain, DOMAIN_BANK[domains[0]])
    actor_type = DOMAIN_ACTORS.get(domain, _pick(actors, index, seed, 11))
    if actor_type not in actors:
        actor_type = _pick(actors, index, seed, 13)
    failure_mode = failures[index % len(failures)]
    subset = _subset_for(domain, failure_mode, index, config)

    return {
        "pair_id": f"p_{index + 1:05d}",
        "domain": domain,
        "actor_type": actor_type,
        "setting": _pick(domain_bank["settings"], index, seed, 17),
        "activity": _pick(domain_bank["activities"], index, seed, 19),
        "signal": _pick(domain_bank["signals"], index, seed, 23),
        "value_mechanism": mechanisms[index % len(mechanisms)],
        "failure_mode": failure_mode,
        "present_template_id": present_templates[index % len(present_templates)],
        "absent_template_id": absent_templates[(index // 2) % len(absent_templates)],
        "register": registers[index % len(registers)],
        "length_band": length_bands[index % len(length_bands)],
        "generator_id": generator_ids[index % len(generator_ids)],
        "prompt_id": prompt_ids[(index // max(1, len(generator_ids))) % len(prompt_ids)],
        "seed": seed,
        "subset": subset,
        "index": index,
    }


def sample_factors(config: Dict[str, Any], n_pairs: int, seed: int | None = None, start_index: int = 0) -> List[Dict[str, Any]]:
    return [sample_factor(index, config, seed=seed) for index in range(start_index, start_index + n_pairs)]
