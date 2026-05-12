from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from .config import copy_config_snapshot, load_config
from .io import append_run_log, existing_pair_ids, read_pairs_jsonl, write_pairs_jsonl
from .providers.anthropic_provider import AnthropicProvider
from .providers.mock import MockProvider
from .providers.openai_provider import OpenAIProvider
from .sampling import sample_factor
from .schemas import Pair


def get_provider(name: str):
    if name == "mock":
        return MockProvider()
    if name == "openai":
        return OpenAIProvider()
    if name == "anthropic":
        return AnthropicProvider()
    raise ValueError(f"Unknown provider: {name}")


def generate_pairs(config: Dict[str, Any], provider_name: str = "mock", n_pairs: int | None = None, seed: int | None = None) -> List[Pair]:
    provider = get_provider(provider_name)
    n_pairs = int(n_pairs or config.get("generation", {}).get("target_pairs", 0))
    seed = int(seed if seed is not None else config.get("seed", 0))
    return [provider.generate_pair(sample_factor(index, config, seed=seed), config) for index in range(n_pairs)]


def run_generate(
    config_path: str | Path,
    provider_name: str = "mock",
    n_pairs: int | None = None,
    seed: int | None = None,
    output_path: str | Path | None = None,
    resume: bool = False,
) -> List[Pair]:
    config = load_config(config_path)
    output_path = output_path or config.get("generation", {}).get("output_jsonl", "data/stage1/raw/pairs.jsonl")
    n_pairs = int(n_pairs or config.get("generation", {}).get("target_pairs", 0))
    seed = int(seed if seed is not None else config.get("seed", 0))
    provider = get_provider(provider_name)
    output = Path(output_path)
    existing_ids = existing_pair_ids(output) if resume else set()
    new_pairs: List[Pair] = []
    for index in range(n_pairs):
        factors = sample_factor(index, config, seed=seed)
        if factors["pair_id"] in existing_ids:
            continue
        new_pairs.append(provider.generate_pair(factors, config))
    write_pairs_jsonl(new_pairs, output, append=resume)
    copy_config_snapshot(config_path, output.parent)
    append_run_log({"command": "generate", "provider": provider_name, "n_pairs": n_pairs, "seed": seed, "output": str(output)})
    return read_pairs_jsonl(output) if resume else new_pairs
