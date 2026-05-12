from __future__ import annotations

import os
from typing import Any, Dict

from ..schemas import Pair


class AnthropicProvider:
    provider_name = "anthropic"

    def __init__(self) -> None:
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is required for the optional Anthropic provider.")

    def generate_pair(self, factors: Dict[str, Any], config: Dict[str, Any]) -> Pair:
        raise NotImplementedError("The Anthropic provider is intentionally optional and not used by offline smoke runs.")
