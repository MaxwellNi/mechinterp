from __future__ import annotations

import math
import re
import string
from collections import Counter
from typing import Dict, Iterable, List, Set


TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*|\d+")
SENTENCE_RE = re.compile(r"[.!?]+")
FIRST_PERSON = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves"}
MODAL_VERBS = {"can", "could", "may", "might", "must", "should", "would"}
ABSTRACT_CUES = {
    "across",
    "basis",
    "cluster",
    "connect",
    "general",
    "mechanism",
    "repeatable",
    "reusable",
    "shared",
    "structure",
    "system",
}
ACTION_VERB_CUES = {
    "build",
    "built",
    "buy",
    "fix",
    "fixed",
    "hire",
    "implement",
    "launch",
    "launched",
    "sell",
    "sold",
    "start",
    "started",
}


def tokenize(text: str) -> List[str]:
    return [match.group(0).lower() for match in TOKEN_RE.finditer(text or "")]


def token_set(text: str) -> Set[str]:
    return set(tokenize(text))


def jaccard(text_a: str, text_b: str) -> float:
    left = token_set(text_a)
    right = token_set(text_b)
    if not left and not right:
        return 1.0
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def sentence_count(text: str) -> int:
    count = len([part for part in SENTENCE_RE.split(text or "") if part.strip()])
    return max(1, count) if text else 0


def type_token_ratio(tokens: Iterable[str]) -> float:
    token_list = list(tokens)
    if not token_list:
        return 0.0
    return len(set(token_list)) / len(token_list)


def punctuation_counts(text: str) -> Dict[str, int]:
    counts = {"punctuation_count": 0, "comma_count": 0, "semicolon_count": 0, "colon_count": 0, "question_count": 0}
    for char in text or "":
        if char in string.punctuation:
            counts["punctuation_count"] += 1
        if char == ",":
            counts["comma_count"] += 1
        elif char == ";":
            counts["semicolon_count"] += 1
        elif char == ":":
            counts["colon_count"] += 1
        elif char == "?":
            counts["question_count"] += 1
    return counts


def text_metrics(text: str) -> Dict[str, float | int | bool]:
    tokens = tokenize(text)
    char_count = len(text or "")
    avg_token_len = sum(len(token) for token in tokens) / len(tokens) if tokens else 0.0
    uppercase_chars = sum(1 for char in text or "" if char.isupper())
    alpha_chars = sum(1 for char in text or "" if char.isalpha())
    first_person_hits = sorted(set(tokens) & FIRST_PERSON)
    metrics: Dict[str, float | int | bool | List[str]] = {
        "token_count": len(tokens),
        "char_count": char_count,
        "sentence_count": sentence_count(text),
        "avg_token_len": round(avg_token_len, 4),
        "type_token_ratio": round(type_token_ratio(tokens), 4),
        "uppercase_ratio": round(uppercase_chars / alpha_chars, 4) if alpha_chars else 0.0,
        "digit_count": sum(char.isdigit() for char in text or ""),
        "first_person_count": sum(1 for token in tokens if token in FIRST_PERSON),
        "first_person_hits": first_person_hits,
        "terminal_punctuation": bool((text or "").strip().endswith((".", "!", "?"))),
    }
    metrics.update(punctuation_counts(text))
    return metrics


def style_feature_dict(text: str) -> Dict[str, float]:
    tokens = tokenize(text)
    counts = Counter(tokens)
    metrics = text_metrics(text)
    numeric_metrics = {key: float(value) for key, value in metrics.items() if isinstance(value, (int, float, bool))}
    numeric_metrics["modal_verb_count"] = float(sum(counts[token] for token in MODAL_VERBS))
    numeric_metrics["abstract_cue_count"] = float(sum(counts[token] for token in ABSTRACT_CUES))
    numeric_metrics["action_verb_cue_count"] = float(sum(counts[token] for token in ACTION_VERB_CUES))
    numeric_metrics["log_char_count"] = math.log1p(float(metrics.get("char_count", 0)))
    return numeric_metrics
