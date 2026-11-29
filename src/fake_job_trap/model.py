"""Small, interpretable bidirectional LSTM for binary job-ad classification."""

from __future__ import annotations

from typing import Any

import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence


class BiLSTMClassifier(nn.Module):
    def __init__(
        self,
        *,
        vocab_size: int,
        embedding_dim: int = 64,
        hidden_size: int = 32,
        dropout: float = 0.35,
        padding_idx: int = 0,
    ) -> None:
        super().__init__()
        if vocab_size < 2:
            raise ValueError("vocab_size must include padding and unknown tokens.")
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=padding_idx)
        self.bilstm = nn.LSTM(
            input_size=embedding_dim,
            hidden_size=hidden_size,
            batch_first=True,
            bidirectional=True,
        )
        self.dropout = nn.Dropout(dropout)
        self.output = nn.Linear(hidden_size * 2, 1)

    def forward(self, token_ids: torch.Tensor, lengths: torch.Tensor) -> torch.Tensor:
        if token_ids.ndim != 2:
            raise ValueError("token_ids must have shape [batch, sequence].")
        if lengths.ndim != 1 or lengths.shape[0] != token_ids.shape[0]:
            raise ValueError("lengths must contain one length per batch row.")
        if torch.any(lengths < 1) or torch.any(lengths > token_ids.shape[1]):
            raise ValueError("Each sequence length must be within the padded width.")

        embedded = self.embedding(token_ids)
        packed = pack_padded_sequence(
            embedded,
            lengths.detach().to(device="cpu"),
            batch_first=True,
            enforce_sorted=False,
        )
        _, (hidden, _) = self.bilstm(packed)
        representation = torch.cat((hidden[-2], hidden[-1]), dim=1)
        return self.output(self.dropout(representation)).squeeze(1)


def create_model(config: dict[str, Any]) -> BiLSTMClassifier:
    return BiLSTMClassifier(
        vocab_size=int(config["vocab_size"]),
        embedding_dim=int(config["embedding_dim"]),
        hidden_size=int(config["hidden_size"]),
        dropout=float(config["dropout"]),
        padding_idx=int(config.get("padding_idx", 0)),
    )
