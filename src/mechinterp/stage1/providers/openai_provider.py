from __future__ import annotations

import os
from typing import Any, Dict

from ..schemas import Pair


class OpenAIProvider:
    provider_name = "openai"

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required for the optional OpenAI provider.")

    def generate_pair(self, factors: Dict[str, Any], config: Dict[str, Any]) -> Pair:
        raise NotImplementedError("The OpenAI provider is intentionally optional and not used by offline smoke runs.")
