"""Binary metrics without adding a scikit-learn dependency."""

from __future__ import annotations

from typing import Sequence

import numpy as np


def _safe_ratio(numerator: int, denominator: int) -> float:
    return float(numerator / denominator) if denominator else 0.0


def roc_auc_score(y_true: Sequence[int], scores: Sequence[float]) -> float | None:
    """Compute rank-based ROC-AUC; return None when only one class is present."""
    labels = np.asarray(y_true, dtype=np.int64)
    values = np.asarray(scores, dtype=np.float64)
    positive_count = int(np.sum(labels == 1))
    negative_count = int(np.sum(labels == 0))
    if positive_count == 0 or negative_count == 0:
        return None

    order = np.argsort(values, kind="mergesort")
    sorted_scores = values[order]
    ranks = np.empty(len(values), dtype=np.float64)
    start = 0
    while start < len(values):
        end = start + 1
        while end < len(values) and sorted_scores[end] == sorted_scores[start]:
            end += 1
        average_rank = ((start + 1) + end) / 2.0
        ranks[order[start:end]] = average_rank
        start = end

    positive_rank_sum = float(np.sum(ranks[labels == 1]))
    return (positive_rank_sum - positive_count * (positive_count + 1) / 2.0) / (
        positive_count * negative_count
    )


def binary_metrics(
    y_true: Sequence[int], scores: Sequence[float], *, threshold: float = 0.5
) -> dict[str, object]:
    if len(y_true) != len(scores) or not y_true:
        raise ValueError("Labels and scores must have the same non-zero length.")
    actual = np.asarray(y_true, dtype=np.int64)
    score_array = np.asarray(scores, dtype=np.float64)
    if not np.isin(actual, (0, 1)).all():
        raise ValueError("Labels must be binary 0/1.")
    if not np.isfinite(score_array).all():
        raise ValueError("Scores must be finite.")

    predicted = (score_array >= threshold).astype(np.int64)
    tn = int(np.sum((actual == 0) & (predicted == 0)))
    fp = int(np.sum((actual == 0) & (predicted == 1)))
    fn = int(np.sum((actual == 1) & (predicted == 0)))
    tp = int(np.sum((actual == 1) & (predicted == 1)))
    precision = _safe_ratio(tp, tp + fp)
    recall = _safe_ratio(tp, tp + fn)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "threshold": threshold,
        "score_interpretation": "uncalibrated sigmoid score; not a calibrated probability",
        "record_count": int(len(actual)),
        "class_distribution": {
            "legitimate_0": int(np.sum(actual == 0)),
            "fraudulent_1": int(np.sum(actual == 1)),
        },
        "accuracy": float(np.mean(predicted == actual)),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "roc_auc": roc_auc_score(actual, score_array),
        "fraud_class": {"precision": precision, "recall": recall, "f1": f1},
        "confusion_matrix": [[tn, fp], [fn, tp]],
        "confusion_matrix_labels": ["legitimate_0", "fraudulent_1"],
    }
