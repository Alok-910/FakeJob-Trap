"""Training-only vocabulary and deterministic text-to-sequence conversion."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

from .preprocessing import normalize_field


TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]", flags=re.UNICODE)
PAD_TOKEN = "<PAD>"
UNKNOWN_TOKEN = "<UNK>"


def normalize_model_text(text: object) -> str:
    """Apply the preprocessing module's canonical normalization at inference too."""
    return normalize_field(text)


def tokenize_text(text: object) -> list[str]:
    normalized = normalize_model_text(text)
    return TOKEN_PATTERN.findall(normalized)


def percentile_sequence_length(
    training_texts: Sequence[str], *, percentile: float = 95.0, cap: int = 512
) -> int:
    """Choose a fixed width using training text only, capped for GPU memory safety."""
    if not training_texts:
        raise ValueError("Cannot determine sequence length from empty training data.")
    if not 0 < percentile <= 100 or cap < 1:
        raise ValueError("percentile must be in (0, 100] and cap must be positive.")
    lengths = sorted(max(1, len(tokenize_text(text))) for text in training_texts)
    index = max(0, math.ceil(percentile / 100.0 * len(lengths)) - 1)
    return max(1, min(cap, lengths[index]))


class Vocabulary:
    """Vocabulary whose fit method consumes only the supplied training texts."""

    def __init__(self, token_to_id: dict[str, int], *, fitted_on: str = "train"):
        self.token_to_id = dict(token_to_id)
        self.fitted_on = fitted_on
        self.id_to_token = {index: token for token, index in self.token_to_id.items()}
        if self.token_to_id.get(PAD_TOKEN) != 0:
            raise ValueError("Padding token must have ID 0.")
        if self.token_to_id.get(UNKNOWN_TOKEN) != 1:
            raise ValueError("Unknown token must have ID 1.")

    @classmethod
    def fit(
        cls,
        training_texts: Iterable[str],
        *,
        max_size: int = 20_000,
        min_frequency: int = 1,
        fitted_on: str = "train",
    ) -> "Vocabulary":
        if max_size < 2 or min_frequency < 1:
            raise ValueError("max_size must be >= 2 and min_frequency >= 1.")
        counts: Counter[str] = Counter()
        text_count = 0
        for text in training_texts:
            counts.update(tokenize_text(text))
            text_count += 1
        if not text_count:
            raise ValueError("Cannot fit a vocabulary on no training texts.")

        ordered = sorted(
            (
                (token, count)
                for token, count in counts.items()
                if count >= min_frequency and token not in {PAD_TOKEN, UNKNOWN_TOKEN}
            ),
            key=lambda item: (-item[1], item[0]),
        )
        tokens = [PAD_TOKEN, UNKNOWN_TOKEN]
        tokens.extend(token for token, _ in ordered[: max_size - 2])
        return cls({token: index for index, token in enumerate(tokens)}, fitted_on=fitted_on)

    @property
    def pad_id(self) -> int:
        return self.token_to_id[PAD_TOKEN]

    @property
    def unknown_id(self) -> int:
        return self.token_to_id[UNKNOWN_TOKEN]

    def encode(self, text: object, sequence_length: int) -> tuple[list[int], int]:
        if sequence_length < 1:
            raise ValueError("sequence_length must be positive.")
        tokens = tokenize_text(text)
        if not tokens:
            raise ValueError("Job advertisement text is empty after normalization.")
        token_ids = [self.token_to_id.get(token, self.unknown_id) for token in tokens]
        token_ids = token_ids[:sequence_length]  # post-truncation
        length = len(token_ids)
        token_ids.extend([self.pad_id] * (sequence_length - length))  # post-padding
        return token_ids, length

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(
                {
                    "format_version": 1,
                    "pad_token": PAD_TOKEN,
                    "unknown_token": UNKNOWN_TOKEN,
                    "fitted_on": self.fitted_on,
                    "token_to_id": self.token_to_id,
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )

    @classmethod
    def load(cls, path: Path) -> "Vocabulary":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("format_version") != 1:
            raise ValueError("Unsupported vocabulary artifact version.")
        return cls(payload["token_to_id"], fitted_on=payload.get("fitted_on", "unknown"))
