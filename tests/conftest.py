from __future__ import annotations

from pathlib import Path

from mechinterp.stage1.config import load_config
from mechinterp.stage1.generation import generate_pairs


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "configs" / "stage1_or.yaml"


def stage1_config():
    return load_config(CONFIG_PATH)


def sample_pairs(n=8):
    return generate_pairs(stage1_config(), provider_name="mock", n_pairs=n, seed=20260512)
