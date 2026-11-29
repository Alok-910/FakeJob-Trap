"""Load saved BiLSTM artifacts and run single-text predictions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

import torch

from .model import create_model
from .text_vectorizer import Vocabulary, normalize_model_text


LABEL_NAMES = {0: "potentially legitimate", 1: "potentially fraudulent"}


def load_model_artifacts(
    models_dir: Path, *, device: torch.device | None = None
) -> tuple[torch.nn.Module, Vocabulary, dict[str, object]]:
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
    config = json.loads((models_dir / "model_config.json").read_text(encoding="utf-8"))
    vocabulary = Vocabulary.load(models_dir / "vocabulary.json")
    checkpoint = torch.load(
        models_dir / "bilstm_best.pt", map_location=device, weights_only=True
    )
    model = create_model(config).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    return model, vocabulary, config


def predict_texts(
    model: torch.nn.Module,
    vocabulary: Vocabulary,
    texts: Sequence[str],
    *,
    sequence_length: int,
    device: torch.device,
    threshold: float = 0.5,
) -> list[dict[str, object]]:
    if not texts:
        return []
    prepared = [normalize_model_text(text) for text in texts]
    if any(not text for text in prepared):
        raise ValueError("Each advertisement must contain usable text.")
    encoded = [vocabulary.encode(text, sequence_length) for text in prepared]
    token_ids = torch.tensor([row[0] for row in encoded], dtype=torch.long, device=device)
    lengths = torch.tensor([row[1] for row in encoded], dtype=torch.long, device=device)

    model.eval()
    with torch.inference_mode():
        logits = model(token_ids, lengths)
        scores = torch.sigmoid(logits).detach().cpu().tolist()
    results: list[dict[str, object]] = []
    for score in scores:
        label = int(score >= threshold)
        results.append(
            {
                "label": label,
                "label_name": LABEL_NAMES[label],
                "score": float(score),
                "score_interpretation": "uncalibrated sigmoid score; not a calibrated probability",
            }
        )
    return results
