"""Strict feature-schema validation and genre inference."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import joblib
import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype


def load_genre_model(
    model_path: Path | str,
    metadata_path: Path | str,
) -> tuple[Any, dict[str, Any]]:
    """Load a persisted classifier and validate its recorded public schema."""
    metadata = json.loads(Path(metadata_path).read_text(encoding="utf-8"))
    feature_columns = metadata.get("feature_columns")
    classes = metadata.get("class_names")
    if (
        not isinstance(feature_columns, list)
        or not feature_columns
        or any(not isinstance(column, str) or not column for column in feature_columns)
        or len(set(feature_columns)) != len(feature_columns)
    ):
        raise ValueError("Model metadata must define unique, non-empty feature columns.")
    if (
        not isinstance(classes, list)
        or not classes
        or any(not isinstance(label, str) or not label.strip() for label in classes)
        or len(set(classes)) != len(classes)
    ):
        raise ValueError("Model metadata must define unique, non-empty genre classes.")
    if metadata.get("feature_count", len(feature_columns)) != len(feature_columns):
        raise ValueError("Recorded feature count does not match model metadata.")
    model = joblib.load(model_path)
    if tuple(str(label) for label in getattr(model, "classes_", ())) != tuple(classes):
        raise ValueError("Saved model classes do not match model metadata.")
    if int(getattr(model, "n_features_in_", -1)) != len(feature_columns):
        raise ValueError("Saved model feature count does not match model metadata.")
    return model, metadata


def _validated_feature_frame(
    frame: pd.DataFrame,
    metadata: Mapping[str, Any],
) -> tuple[pd.DataFrame, pd.Series | None]:
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Inference input must be a pandas DataFrame.")
    if frame.columns.duplicated().any():
        raise ValueError("Inference input contains duplicate column names.")
    track_ids = None
    if "track_id" in frame.columns:
        track_ids = frame["track_id"].reset_index(drop=True)
    feature_frame = frame.drop(columns=["track_id"], errors="ignore")
    expected = tuple(metadata["feature_columns"])
    actual = tuple(feature_frame.columns)
    if actual != expected:
        missing = [column for column in expected if column not in actual]
        extra = [column for column in actual if column not in expected]
        raise ValueError(
            "Inference feature schema must match the trained feature order exactly; "
            f"missing={missing}, extra={extra}, order_matches={not missing and not extra}."
        )
    invalid_types = [
        column
        for column in expected
        if not is_numeric_dtype(feature_frame[column].dtype)
        or is_bool_dtype(feature_frame[column].dtype)
    ]
    if invalid_types:
        raise TypeError(f"Inference features must be numeric: {invalid_types}")
    values = feature_frame.to_numpy(dtype=np.float64)
    if not np.isfinite(values).all():
        raise ValueError("Inference features contain missing or infinite values.")
    if track_ids is not None and track_ids.isna().any():
        raise ValueError("Input track_id values cannot be missing.")
    return feature_frame, track_ids


def supports_probabilities(model: Any, metadata: Mapping[str, Any]) -> bool:
    """Report probability support without mistaking SVC's disabled method for support."""
    if metadata.get("probabilities_available") is False:
        return False
    steps = getattr(model, "steps", None)
    estimator = steps[-1][1] if steps else model
    if getattr(estimator, "probability", None) is False:
        return False
    return callable(getattr(model, "predict_proba", None))


def predict_genres(
    model: Any,
    metadata: Mapping[str, Any],
    features: pd.DataFrame | Mapping[str, Any],
) -> pd.DataFrame:
    """Predict one or more rows and include probabilities only when supported."""
    frame = (
        features.copy()
        if isinstance(features, pd.DataFrame)
        else pd.DataFrame([dict(features)])
    )
    X, track_ids = _validated_feature_frame(frame, metadata)
    predictions = model.predict(X)
    classes = tuple(metadata["class_names"])
    if any(str(label) not in classes for label in predictions):
        raise ValueError("Model returned a genre outside its recorded class set.")

    output: dict[str, Any] = {"predicted_genre": predictions}
    if track_ids is not None:
        output = {"track_id": track_ids.to_numpy(), **output}
    if supports_probabilities(model, metadata):
        predict_proba = model.predict_proba
        probabilities = np.asarray(predict_proba(X), dtype=np.float64)
        if probabilities.shape != (len(X), len(classes)):
            raise ValueError("Model probability output does not match the class schema.")
        if not np.isfinite(probabilities).all():
            raise ValueError("Model returned non-finite class probabilities.")
        if not np.allclose(probabilities.sum(axis=1), 1.0, atol=1e-6):
            raise ValueError("Model class probabilities do not sum to one.")
        for index, label in enumerate(classes):
            output[f"probability_{label}"] = probabilities[:, index]
    return pd.DataFrame(output)


def predict_from_csv(
    input_path: Path | str,
    model: Any,
    metadata: Mapping[str, Any],
) -> pd.DataFrame:
    """Read a feature CSV and return strict-schema genre predictions."""
    frame = pd.read_csv(input_path)
    return predict_genres(model, metadata, frame)
