"""Adapter between HTTP requests and the existing trained-model inference path."""

from __future__ import annotations

from pathlib import Path
import torch

from fake_job_trap.inference import LABEL_NAMES, load_model_artifacts, predict_texts

from ..config import Settings
from .artifact_downloader import remote_artifacts_enabled, temporary_verified_artifacts

MODEL_NAME = "FAKE JOB TRAP BiLSTM"
DISCLAIMER = (
    "This is an advisory screening result based on an uncalibrated model score. "
    "It cannot prove that an advertisement is fraudulent or legitimate. "
    "Verify the employer and posting independently."
)


class EmptyAdvertisementError(ValueError):
    """Raised when no supplied field contains meaningful normalized text."""


class ModelPredictionService:
    """Loads model artifacts once and reuses them for each request."""

    def __init__(self, models_dir: Path) -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model, self.vocabulary, self.config = load_model_artifacts(
            models_dir, device=self.device
        )
        best_epoch = self.config.get("best_epoch", "unknown")
        self.model_identifier = f"fake-job-trap-bilstm-pytorch-epoch-{best_epoch}"
        if self.device.type == "cuda":
            self.device_description = f"cuda:0 ({torch.cuda.get_device_name(0)})"
        else:
            self.device_description = "cpu"

    def predict_text(self, text: str) -> dict[str, object]:
        if not text or not text.strip():
            raise EmptyAdvertisementError("At least one field must contain meaningful text.")
        result = predict_texts(
            self.model,
            self.vocabulary,
            [text],
            sequence_length=int(self.config["sequence_length"]),
            device=self.device,
            threshold=float(self.config.get("decision_threshold", 0.5)),
        )[0]
        label = int(result["label"])
        if self.device.type == "cuda":
            torch.cuda.synchronize(self.device)
        return {
            "label": label,
            "prediction": LABEL_NAMES[label],
            "score": float(result["score"]),
            "score_interpretation": str(result["score_interpretation"]),
            "advisory_message": (
                "The model flagged language patterns associated with fraudulent postings. "
                "Verify the employer independently and do not pay recruitment fees."
                if label == 1
                else "The model did not flag this advertisement as potentially fraudulent. "
                "That is not proof of legitimacy; verify the employer independently."
            ),
            "model_identifier": self.model_identifier,
            "disclaimer": DISCLAIMER,
        }


def load_model_service(settings: Settings) -> ModelPredictionService:
    """Factory kept separate to support startup error handling and tests."""
    if not remote_artifacts_enabled(settings):
        return ModelPredictionService(settings.models_dir)
    with temporary_verified_artifacts(settings) as temporary_models_dir:
        # The checkpoint, vocabulary and config are read into memory here.
        # The temporary download/cache directory is removed on context exit.
        return ModelPredictionService(temporary_models_dir)
