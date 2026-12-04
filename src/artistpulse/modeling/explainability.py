"""Feature-importance utilities for validation-only model interpretation."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance


def random_forest_importance(
    estimator: Any, feature_names: tuple[str, ...] | list[str]
) -> pd.DataFrame:
    """Return finite, nonnegative built-in impurity importances."""
    values = np.asarray(estimator.feature_importances_, dtype=np.float64)
    if values.shape != (len(feature_names),) or not np.isfinite(values).all():
        raise ValueError("Random Forest importance does not match the feature schema.")
    if np.any(values < 0):
        raise ValueError("Random Forest importances cannot be negative.")
    frame = pd.DataFrame(
        {
            "importance_type": "random_forest_impurity",
            "feature": list(feature_names),
            "class_label": "",
            "importance": values,
        }
    ).sort_values("importance", ascending=False, kind="mergesort")
    frame["rank"] = np.arange(1, len(frame) + 1)
    return frame.reset_index(drop=True)


def logistic_regression_coefficients(
    estimator: Any,
    feature_names: tuple[str, ...] | list[str],
    classes: tuple[str, ...] | list[str],
) -> pd.DataFrame:
    """Return signed, class-specific coefficients from a fitted logistic model."""
    model_classes = tuple(str(value) for value in estimator.classes_)
    expected_classes = tuple(str(value) for value in classes)
    coefficients = np.asarray(estimator.coef_, dtype=np.float64)
    expected_shape = (len(expected_classes), len(feature_names))
    if model_classes != expected_classes or coefficients.shape != expected_shape:
        raise ValueError("Logistic coefficients do not match the class/feature schema.")
    if not np.isfinite(coefficients).all():
        raise ValueError("Logistic coefficients contain non-finite values.")

    records = []
    for row_index, label in enumerate(expected_classes):
        order = np.argsort(-np.abs(coefficients[row_index]), kind="mergesort")
        for rank, feature_index in enumerate(order, start=1):
            records.append(
                {
                    "importance_type": "logistic_coefficient",
                    "feature": feature_names[feature_index],
                    "class_label": label,
                    "importance": float(coefficients[row_index, feature_index]),
                    "rank": rank,
                }
            )
    return pd.DataFrame.from_records(records)


def validation_permutation_importance(
    estimator: Any,
    X_validation: pd.DataFrame,
    y_validation: pd.Series,
    feature_names: tuple[str, ...] | list[str],
    seed: int = 42,
    repeats: int = 5,
) -> pd.DataFrame:
    """Measure validation macro-F1 loss after independently permuting features."""
    if tuple(X_validation.columns) != tuple(feature_names):
        raise ValueError("Validation feature columns do not match the fitted schema.")
    if repeats < 1:
        raise ValueError("Permutation importance requires at least one repeat.")
    result = permutation_importance(
        estimator,
        X_validation,
        y_validation,
        scoring="f1_macro",
        n_repeats=repeats,
        random_state=seed,
        n_jobs=1,
        max_samples=0.75,
    )
    means = np.asarray(result.importances_mean, dtype=np.float64)
    standard_deviations = np.asarray(result.importances_std, dtype=np.float64)
    if (
        means.shape != (len(feature_names),)
        or standard_deviations.shape != means.shape
        or not np.isfinite(means).all()
        or not np.isfinite(standard_deviations).all()
    ):
        raise ValueError("Permutation importance returned invalid values.")
    frame = pd.DataFrame(
        {
            "importance_type": "validation_permutation_macro_f1",
            "feature": list(feature_names),
            "class_label": "",
            "importance": means,
            "importance_std": standard_deviations,
        }
    ).sort_values("importance", ascending=False, kind="mergesort")
    frame["rank"] = np.arange(1, len(frame) + 1)
    return frame.reset_index(drop=True)
