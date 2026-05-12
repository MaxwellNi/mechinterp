from __future__ import annotations

from typing import Any, Dict, Protocol

from ..schemas import Pair


class PairProvider(Protocol):
    provider_name: str

    def generate_pair(self, factors: Dict[str, Any], config: Dict[str, Any]) -> Pair:
        """Generate one contrastive pair from already sampled factors."""
