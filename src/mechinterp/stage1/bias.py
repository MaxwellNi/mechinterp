from __future__ import annotations

import math
from typing import Iterable, List


def sigmoid(value: float) -> float:
    if value >= 0:
        z = math.exp(-value)
        return 1.0 / (1.0 + z)
    z = math.exp(value)
    return z / (1.0 + z)


def scaled_bias_score(p_present: float, p_absent: float) -> float:
    raw = ((float(p_present) + (1.0 - float(p_absent))) / 2.0) - 0.5
    return max(0.0, min(1.0, 2.0 * max(0.0, raw)))


def combined_bias_score(lexical_bias: float, style_bias: float, lexical_weight: float = 0.6) -> float:
    lexical_weight = max(0.0, min(1.0, lexical_weight))
    return max(0.0, min(1.0, lexical_weight * lexical_bias + (1.0 - lexical_weight) * style_bias))


def minmax_scale(values: Iterable[float]) -> List[float]:
    values = [float(value) for value in values]
    if not values:
        return []
    lo = min(values)
    hi = max(values)
    if hi == lo:
        return [0.5 for _ in values]
    return [(value - lo) / (hi - lo) for value in values]
