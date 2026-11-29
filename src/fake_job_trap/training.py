"""Reproducible GPU training/evaluation command for the FAKE JOB TRAP BiLSTM."""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from .evaluation import binary_metrics
from .inference import load_model_artifacts
from .model import BiLSTMClassifier
from .model_data import JobRecord, JobTextDataset, collate_job_batch, load_split_csv
from .text_vectorizer import Vocabulary, percentile_sequence_length


SEED = 42
BATCH_SIZE = 32
MAX_EPOCHS = 30
EARLY_STOPPING_PATIENCE = 5
LEARNING_RATE = 1e-3
MAX_VOCABULARY_SIZE = 20_000
MAX_SEQUENCE_LENGTH = 1024
EMBEDDING_DIM = 64
HIDDEN_SIZE = 32
DROPOUT = 0.35
DECISION_THRESHOLD = 0.5


def set_reproducible_seeds(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def require_cuda_device() -> torch.device:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Selected device: {device}")
    if device.type != "cuda":
        raise RuntimeError("CUDA is required for this training task; CPU fallback is disabled.")
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    return device


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(path)


def class_distribution(records: list[JobRecord]) -> dict[str, int]:
    counts = Counter(record.label for record in records)
    return {"0": counts.get(0, 0), "1": counts.get(1, 0)}


def verify_split_metadata(root: Path, train_records: list[JobRecord], val_records: list[JobRecord]) -> None:
    metadata_path = root / "data" / "processed" / "split_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    expected = {
        "train": len(train_records),
        "validation": len(val_records),
    }
    for name, actual_count in expected.items():
        recorded = metadata.get("splits", {}).get(name, {}).get("rows")
        if recorded != actual_count:
            raise ValueError(f"{name} row count {actual_count} disagrees with split metadata {recorded}.")
    leakage = metadata.get("leakage_check", {})
    if not leakage.get("passed") or leakage.get("normalized_text_overlap") != 0:
        raise ValueError("Saved split metadata does not confirm zero normalized-text overlap.")


def _run_epoch(
    model: BiLSTMClassifier,
    loader: DataLoader,
    *,
    device: torch.device,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer | None,
) -> dict[str, float]:
    training = optimizer is not None
    model.train(training)
    total_loss = 0.0
    total_correct = 0
    total_records = 0

    context = torch.enable_grad() if training else torch.no_grad()
    with context:
        for token_ids, lengths, labels in loader:
            token_ids = token_ids.to(device, non_blocking=True)
            lengths = lengths.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)
            if training:
                optimizer.zero_grad(set_to_none=True)
            logits = model(token_ids, lengths)
            loss = criterion(logits, labels)
            if training:
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                optimizer.step()

            count = int(labels.shape[0])
            total_loss += float(loss.detach().item()) * count
            total_correct += int(((logits.detach() >= 0.0) == (labels >= 0.5)).sum().item())
            total_records += count

    return {
        "loss": total_loss / total_records,
        "accuracy": total_correct / total_records,
    }


def save_checkpoint(
    path: Path,
    model: BiLSTMClassifier,
    model_config: dict[str, Any],
    *,
    epoch: int,
    validation_loss: float,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    state = {name: tensor.detach().cpu() for name, tensor in model.state_dict().items()}
    torch.save(
        {
            "format_version": 1,
            "model_state_dict": state,
            "model_config": model_config,
            "best_epoch": epoch,
            "best_validation_loss": validation_loss,
        },
        path,
    )


def assert_no_text_overlap(left: list[JobRecord], right: list[JobRecord], pair_name: str) -> None:
    overlap = {record.text for record in left} & {record.text for record in right}
    if overlap:
        raise ValueError(f"Found {len(overlap)} normalized-text overlap(s) for {pair_name}.")


def _collect_test_scores(
    model: BiLSTMClassifier,
    loader: DataLoader,
    *,
    device: torch.device,
) -> tuple[list[int], list[float]]:
    """Make a single pass through the held-out test loader and return raw scores."""
    labels_out: list[int] = []
    scores_out: list[float] = []
    model.eval()
    with torch.no_grad():
        for token_ids, lengths, labels in loader:
            logits = model(
                token_ids.to(device, non_blocking=True),
                lengths.to(device, non_blocking=True),
            )
            scores = torch.sigmoid(logits).detach().cpu().tolist()
            scores_out.extend(float(score) for score in scores)
            labels_out.extend(int(label) for label in labels.tolist())
    return labels_out, scores_out


def create_plots(history: list[dict[str, float]], metrics: dict[str, object], figures_dir: Path) -> None:
    figures_dir.mkdir(parents=True, exist_ok=True)
    epochs = [row["epoch"] for row in history]

    fig, axis = plt.subplots(figsize=(7, 4.5))
    axis.plot(epochs, [row["train_loss"] for row in history], marker="o", label="Train")
    axis.plot(epochs, [row["validation_loss"] for row in history], marker="o", label="Validation")
    axis.set(title="BiLSTM Loss by Epoch", xlabel="Epoch", ylabel="Binary cross-entropy loss")
    axis.grid(alpha=0.25)
    axis.legend()
    fig.tight_layout()
    fig.savefig(figures_dir / "bilstm_loss.png", dpi=160)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(7, 4.5))
    axis.plot(epochs, [row["train_accuracy"] for row in history], marker="o", label="Train")
    axis.plot(epochs, [row["validation_accuracy"] for row in history], marker="o", label="Validation")
    axis.set(title="BiLSTM Accuracy by Epoch", xlabel="Epoch", ylabel="Accuracy", ylim=(0, 1))
    axis.grid(alpha=0.25)
    axis.legend()
    fig.tight_layout()
    fig.savefig(figures_dir / "bilstm_accuracy.png", dpi=160)
    plt.close(fig)

    matrix = np.asarray(metrics["confusion_matrix"], dtype=np.int64)
    fig, axis = plt.subplots(figsize=(5.5, 4.5))
    image = axis.imshow(matrix, cmap="Blues")
    axis.set(
        xticks=[0, 1],
        yticks=[0, 1],
        xticklabels=["Legitimate", "Fraudulent"],
        yticklabels=["Legitimate", "Fraudulent"],
        xlabel="Predicted label",
        ylabel="Actual label",
        title="Held-out Test Confusion Matrix",
    )
    midpoint = matrix.max() / 2 if matrix.size else 0
    for row in range(2):
        for column in range(2):
            axis.text(
                column,
                row,
                str(int(matrix[row, column])),
                ha="center",
                va="center",
                color="white" if matrix[row, column] > midpoint else "black",
            )
    fig.colorbar(image, ax=axis, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(figures_dir / "bilstm_confusion_matrix.png", dpi=160)
    plt.close(fig)


def train_and_evaluate(root: Path) -> dict[str, object]:
    set_reproducible_seeds(SEED)
    device = require_cuda_device()
    processed = root / "data" / "processed"
    models_dir = root / "models"
    reports_model_dir = root / "reports" / "model"
    figures_dir = root / "reports" / "figures"

    train_records = load_split_csv(processed / "train.csv")
    validation_records = load_split_csv(processed / "validation.csv")
    verify_split_metadata(root, train_records, validation_records)
    assert_no_text_overlap(train_records, validation_records, "train-validation")

    train_counts = Counter(record.label for record in train_records)
    if not train_counts.get(0) or not train_counts.get(1):
        raise ValueError("Training data must contain both binary classes.")
    imbalance_ratio = max(train_counts.values()) / min(train_counts.values())
    use_class_weight = imbalance_ratio >= 1.5
    print(f"Train rows: {len(train_records)}; classes: {dict(sorted(train_counts.items()))}")
    print(f"Validation rows: {len(validation_records)}; classes: {class_distribution(validation_records)}")
    print(f"Train class ratio (majority/minority): {imbalance_ratio:.3f}")
    print("Class weighting: " + ("enabled" if use_class_weight else "not used; train imbalance is modest"))

    train_texts = [record.text for record in train_records]
    vocabulary = Vocabulary.fit(
        train_texts,
        max_size=MAX_VOCABULARY_SIZE,
        min_frequency=1,
        fitted_on="data/processed/train.csv only",
    )
    sequence_length = percentile_sequence_length(
        train_texts, percentile=95, cap=MAX_SEQUENCE_LENGTH
    )

    model_config: dict[str, Any] = {
        "format_version": 1,
        "architecture": "Embedding -> Bidirectional LSTM -> Dropout -> Linear(1 logit)",
        "vocab_size": len(vocabulary.token_to_id),
        "embedding_dim": EMBEDDING_DIM,
        "hidden_size": HIDDEN_SIZE,
        "bidirectional": True,
        "lstm_layers": 1,
        "dropout": DROPOUT,
        "padding_idx": vocabulary.pad_id,
        "sequence_length": sequence_length,
        "sequence_length_policy": "95th percentile of training token lengths, capped at 1024",
        "tokenizer": {
            "pattern": r"\w+|[^\w\s]",
            "vocabulary_max_size": MAX_VOCABULARY_SIZE,
            "minimum_token_frequency": 1,
            "fitted_on": "training split only",
            "padding": "post; pad token ID 0",
            "truncation": "post",
            "unknown_token_id": vocabulary.unknown_id,
            "normalization": "normalize_field from preprocessing.py",
        },
        "label_mapping": {"0": "legitimate", "1": "fraudulent"},
        "training": {
            "seed": SEED,
            "maximum_epochs": MAX_EPOCHS,
            "batch_size": BATCH_SIZE,
            "learning_rate": LEARNING_RATE,
            "optimizer": "Adam",
            "loss": "BCEWithLogitsLoss",
            "early_stopping_monitor": "validation loss",
            "early_stopping_patience": EARLY_STOPPING_PATIENCE,
            "gradient_norm_clip": 1.0,
            "class_weighting": "train-derived pos_weight" if use_class_weight else "none",
            "train_majority_minority_ratio": imbalance_ratio,
            "class_weight_threshold": 1.5,
            "device": str(device),
        },
        "decision_threshold": DECISION_THRESHOLD,
        "score_note": "Sigmoid outputs are uncalibrated scores, not calibrated probabilities.",
    }
    models_dir.mkdir(parents=True, exist_ok=True)
    reports_model_dir.mkdir(parents=True, exist_ok=True)
    vocabulary.save(models_dir / "vocabulary.json")
    write_json(models_dir / "model_config.json", model_config)
    write_json(models_dir / "label_mapping.json", {"0": "legitimate", "1": "fraudulent"})

    train_data = JobTextDataset(train_records, vocabulary, sequence_length)
    val_data = JobTextDataset(validation_records, vocabulary, sequence_length)
    loader_generator = torch.Generator().manual_seed(SEED)
    train_loader = DataLoader(
        train_data,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0,
        pin_memory=True,
        generator=loader_generator,
        collate_fn=collate_job_batch,
    )
    validation_loader = DataLoader(
        val_data,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
        pin_memory=True,
        collate_fn=collate_job_batch,
    )

    model = BiLSTMClassifier(
        vocab_size=len(vocabulary.token_to_id),
        embedding_dim=EMBEDDING_DIM,
        hidden_size=HIDDEN_SIZE,
        dropout=DROPOUT,
        padding_idx=vocabulary.pad_id,
    ).to(device)

    positive_weight = None
    if use_class_weight:
        positive_weight = torch.tensor(
            [train_counts[0] / train_counts[1]], dtype=torch.float32, device=device
        )
    criterion = nn.BCEWithLogitsLoss(pos_weight=positive_weight)
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    checkpoint_path = models_dir / "bilstm_best.pt"
    history: list[dict[str, float]] = []
    best_validation_loss = math.inf
    best_epoch = 0
    best_validation_row: dict[str, float] | None = None
    epochs_without_improvement = 0

    for epoch in range(1, MAX_EPOCHS + 1):
        start_time = time.perf_counter()
        train_result = _run_epoch(
            model,
            train_loader,
            device=device,
            criterion=criterion,
            optimizer=optimizer,
        )
        validation_result = _run_epoch(
            model,
            validation_loader,
            device=device,
            criterion=criterion,
            optimizer=None,
        )
        row = {
            "epoch": epoch,
            "train_loss": train_result["loss"],
            "train_accuracy": train_result["accuracy"],
            "validation_loss": validation_result["loss"],
            "validation_accuracy": validation_result["accuracy"],
            "epoch_seconds": time.perf_counter() - start_time,
        }
        history.append(row)
        print(
            f"Epoch {epoch:02d}/{MAX_EPOCHS} | "
            f"train loss {row['train_loss']:.4f}, acc {row['train_accuracy']:.4f} | "
            f"val loss {row['validation_loss']:.4f}, acc {row['validation_accuracy']:.4f}"
        )

        if row["validation_loss"] < best_validation_loss:
            best_validation_loss = row["validation_loss"]
            best_epoch = epoch
            best_validation_row = row.copy()
            epochs_without_improvement = 0
            save_checkpoint(
                checkpoint_path,
                model,
                model_config,
                epoch=best_epoch,
                validation_loss=best_validation_loss,
            )
        else:
            epochs_without_improvement += 1

        write_json(models_dir / "training_history.json", history)
        write_json(reports_model_dir / "training_history.json", history)
        if epochs_without_improvement >= EARLY_STOPPING_PATIENCE:
            print(f"Early stopping after epoch {epoch}; best epoch was {best_epoch}.")
            break

    if best_epoch == 0 or best_validation_row is None or not checkpoint_path.is_file():
        raise RuntimeError("Training ended without a best validation checkpoint.")
    model_config["best_epoch"] = best_epoch
    model_config["best_validation_loss"] = best_validation_loss
    write_json(models_dir / "model_config.json", model_config)

    # Model selection is complete before the test CSV is first opened.
    selected_model, selected_vocabulary, selected_config = load_model_artifacts(
        models_dir, device=device
    )
    test_records = load_split_csv(processed / "test.csv")
    assert_no_text_overlap(train_records, test_records, "train-test")
    assert_no_text_overlap(validation_records, test_records, "validation-test")
    test_data = JobTextDataset(
        test_records, selected_vocabulary, int(selected_config["sequence_length"])
    )
    test_loader = DataLoader(
        test_data,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
        pin_memory=True,
        collate_fn=collate_job_batch,
    )
    y_true, scores = _collect_test_scores(selected_model, test_loader, device=device)
    metrics = binary_metrics(y_true, scores, threshold=DECISION_THRESHOLD)
    metrics["test_split_leakage_check"] = {
        "train_test_overlap": 0,
        "validation_test_overlap": 0,
    }
    metrics["best_epoch_selected_on_validation"] = best_epoch
    metrics["best_validation"] = {
        "loss": best_validation_row["validation_loss"],
        "accuracy": best_validation_row["validation_accuracy"],
    }
    metrics["training_environment"] = {
        "device": str(device),
        "gpu_name": torch.cuda.get_device_name(0),
        "torch_version": torch.__version__,
        "cuda_runtime": torch.version.cuda,
    }
    write_json(models_dir / "evaluation_metrics.json", metrics)
    write_json(reports_model_dir / "evaluation_metrics.json", metrics)
    (reports_model_dir / "confusion_matrix.csv").write_text(
        "actual/predicted,legitimate_0,fraudulent_1\n"
        f"legitimate_0,{metrics['confusion_matrix'][0][0]},{metrics['confusion_matrix'][0][1]}\n"
        f"fraudulent_1,{metrics['confusion_matrix'][1][0]},{metrics['confusion_matrix'][1][1]}\n",
        encoding="utf-8",
    )
    create_plots(history, metrics, figures_dir)

    result = {
        "training_epochs_completed": len(history),
        "best_epoch": best_epoch,
        "best_validation": metrics["best_validation"],
        "test_metrics": metrics,
        "artifacts": {
            "checkpoint": str(checkpoint_path),
            "vocabulary": str(models_dir / "vocabulary.json"),
            "model_config": str(models_dir / "model_config.json"),
            "label_mapping": str(models_dir / "label_mapping.json"),
            "training_history": str(models_dir / "training_history.json"),
            "evaluation_metrics": str(models_dir / "evaluation_metrics.json"),
            "plots": [
                str(figures_dir / "bilstm_loss.png"),
                str(figures_dir / "bilstm_accuracy.png"),
                str(figures_dir / "bilstm_confusion_matrix.png"),
            ],
        },
    }
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return result


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(
        description="Train and evaluate the FAKE JOB TRAP BiLSTM on local CUDA."
    )
    parser.add_argument("--root", type=Path, default=project_root)
    args = parser.parse_args()
    train_and_evaluate(args.root.resolve())


if __name__ == "__main__":
    main()
