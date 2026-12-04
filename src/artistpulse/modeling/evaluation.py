"""Reusable classification metrics and timing helpers."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_predictions(
    y_true: Any,
    y_pred: Any,
    labels: tuple[str, ...] | list[str],
) -> dict[str, Any]:
    """Return aggregate and per-class metrics with stable label ordering."""
    label_list = list(labels)
    report = classification_report(
        y_true,
        y_pred,
        labels=label_list,
        output_dict=True,
        zero_division=0,
    )
    per_class = {
        label: {
            "precision": float(report[label]["precision"]),
            "recall": float(report[label]["recall"]),
            "f1": float(report[label]["f1-score"]),
            "support": int(report[label]["support"]),
        }
        for label in label_list
    }
    matrix = confusion_matrix(y_true, y_pred, labels=label_list)
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(
            precision_score(
                y_true, y_pred, labels=label_list, average="macro", zero_division=0
            )
        ),
        "macro_recall": float(
            recall_score(
                y_true, y_pred, labels=label_list, average="macro", zero_division=0
            )
        ),
        "macro_f1": float(
            f1_score(y_true, y_pred, labels=label_list, average="macro", zero_division=0)
        ),
        "weighted_f1": float(
            f1_score(
                y_true,
                y_pred,
                labels=label_list,
                average="weighted",
                zero_division=0,
            )
        ),
        "per_class": per_class,
        "confusion_matrix": matrix.astype(int).tolist(),
    }


def classification_report_text(
    y_true: Any,
    y_pred: Any,
    labels: tuple[str, ...] | list[str],
) -> str:
    """Format a complete per-class classification report."""
    from sklearn.metrics import classification_report

    return classification_report(
        y_true,
        y_pred,
        labels=list(labels),
        target_names=list(labels),
        zero_division=0,
        digits=4,
    )


def validate_confusion_matrix(
    matrix: list[list[int]], class_count: int
) -> np.ndarray:
    """Validate a serialized confusion matrix before plotting or reporting."""
    result = np.asarray(matrix, dtype=int)
    if result.shape != (class_count, class_count) or np.any(result < 0):
        raise ValueError("Confusion matrix has an invalid shape or negative count.")
    return result
