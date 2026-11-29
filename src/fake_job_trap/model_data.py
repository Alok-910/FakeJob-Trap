"""CSV loading and PyTorch Dataset/DataLoader support for processed splits."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import torch
from torch.nn.utils.rnn import pad_sequence
from torch.utils.data import Dataset

from .text_vectorizer import Vocabulary, normalize_model_text


@dataclass(frozen=True)
class JobRecord:
    text: str
    label: int


def load_split_csv(path: Path) -> list[JobRecord]:
    """Read, validate and re-normalize a processed text/label split read-only."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not {"text", "label"}.issubset(reader.fieldnames):
            raise ValueError(f"{path} must contain text and label columns.")
        records: list[JobRecord] = []
        for row_number, row in enumerate(reader, start=2):
            text = normalize_model_text(row.get("text", ""))
            raw_label = (row.get("label") or "").strip()
            if not text:
                raise ValueError(f"{path}: empty text at CSV row {row_number}.")
            try:
                label = int(raw_label)
            except ValueError as exc:
                raise ValueError(
                    f"{path}: invalid label {raw_label!r} at CSV row {row_number}."
                ) from exc
            if label not in (0, 1):
                raise ValueError(
                    f"{path}: expected binary label 0 or 1 at row {row_number}."
                )
            records.append(JobRecord(text=text, label=label))
    if not records:
        raise ValueError(f"{path} contains no records.")
    return records


class JobTextDataset(Dataset[tuple[torch.Tensor, torch.Tensor, torch.Tensor]]):
    """Pre-encoded fixed-width examples; labels remain binary 0/1 floats."""

    def __init__(
        self,
        records: Sequence[JobRecord],
        vocabulary: Vocabulary,
        sequence_length: int,
    ) -> None:
        if not records:
            raise ValueError("Dataset cannot be empty.")
        self.examples: list[tuple[torch.Tensor, torch.Tensor, torch.Tensor]] = []
        for record in records:
            ids, length = vocabulary.encode(record.text, sequence_length)
            self.examples.append(
                (
                    torch.tensor(ids[:length], dtype=torch.long),
                    torch.tensor(length, dtype=torch.long),
                    torch.tensor(float(record.label), dtype=torch.float32),
                )
            )

    def __len__(self) -> int:
        return len(self.examples)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        return self.examples[index]


def collate_job_batch(
    batch: Sequence[tuple[torch.Tensor, torch.Tensor, torch.Tensor]],
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Pad each batch only to its longest sequence, using post-padding ID zero."""
    sequences, lengths, labels = zip(*batch)
    padded = pad_sequence(sequences, batch_first=True, padding_value=0)
    return padded, torch.stack(lengths), torch.stack(labels)
