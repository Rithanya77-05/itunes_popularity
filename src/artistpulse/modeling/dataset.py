"""Leakage-aware loading and validation of the Week 3 feature splits."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype

METADATA_COLUMNS = ("track_id", "genre_top", "extraction_status", "error_message")
EXPECTED_GENRES = (
    "Electronic",
    "Experimental",
    "Folk",
    "Hip-Hop",
    "Instrumental",
    "International",
    "Pop",
    "Rock",
)


@dataclass(frozen=True)
class TrainValidationData:
    """Validated training and validation matrices with their feature schema."""

    X_train: pd.DataFrame
    y_train: pd.Series
    X_validation: pd.DataFrame
    y_validation: pd.Series
    feature_columns: tuple[str, ...]
    classes: tuple[str, ...]
    train_track_ids: tuple[int, ...]
    validation_track_ids: tuple[int, ...]


@dataclass(frozen=True)
class FeatureSplit:
    """Validated single split, used for the final held-out evaluation only."""

    X: pd.DataFrame
    y: pd.Series
    track_ids: tuple[int, ...]


def _load_split(
    path: Path | str, split_name: str
) -> tuple[pd.DataFrame, pd.Series, tuple[int, ...]]:
    frame = pd.read_csv(path)
    missing_columns = set(METADATA_COLUMNS) - set(frame.columns)
    if missing_columns:
        raise ValueError(
            f"{split_name} data is missing required columns: {sorted(missing_columns)}"
        )
    if frame["track_id"].isna().any():
        raise ValueError(f"{split_name} data contains missing track IDs.")
    if frame["track_id"].duplicated().any():
        raise ValueError(f"{split_name} data contains duplicate track IDs.")
    if frame["genre_top"].isna().any():
        raise ValueError(f"{split_name} data contains missing genre labels.")

    successful = frame.loc[frame["extraction_status"] == "success"].copy()
    if successful.empty:
        raise ValueError(f"{split_name} data has no successful feature rows.")

    feature_columns = [
        column for column in frame.columns if column not in METADATA_COLUMNS
    ]
    if len(feature_columns) != 75 or len(set(feature_columns)) != 75:
        raise ValueError(
            f"{split_name} data must have exactly 75 unique feature columns; "
            f"found {len(feature_columns)}."
        )

    features = successful.loc[:, feature_columns]
    invalid_types = [
        column
        for column in feature_columns
        if not is_numeric_dtype(features[column].dtype)
        or is_bool_dtype(features[column].dtype)
    ]
    if invalid_types:
        raise TypeError(
            f"{split_name} data contains non-numeric feature columns: {invalid_types}"
        )
    values = features.to_numpy(dtype=np.float64)
    if not np.isfinite(values).all():
        raise ValueError(
            f"{split_name} data contains missing or infinite feature values."
        )

    labels = successful["genre_top"].astype(str)
    track_ids = tuple(successful["track_id"].astype(int).tolist())
    return features.reset_index(drop=True), labels.reset_index(drop=True), track_ids


def load_test_split(
    path: Path | str,
    expected_feature_columns: tuple[str, ...] | list[str],
    expected_classes: tuple[str, ...] = EXPECTED_GENRES,
) -> FeatureSplit:
    """Load and validate one held-out split for the one-time final evaluation."""
    features, labels, track_ids = _load_split(path, "Test")
    if tuple(features.columns) != tuple(expected_feature_columns):
        raise ValueError("Test feature columns differ from the approved feature schema.")
    if set(labels.unique()) != set(expected_classes):
        raise ValueError("Test labels differ from the expected eight genre classes.")
    return FeatureSplit(features, labels, track_ids)


def load_train_validation(
    train_path: Path | str,
    validation_path: Path | str,
    expected_classes: tuple[str, ...] = EXPECTED_GENRES,
) -> TrainValidationData:
    """Load only train and validation CSVs; never opens or infers a test path."""
    X_train, y_train, train_track_ids = _load_split(train_path, "Training")
    X_validation, y_validation, validation_track_ids = _load_split(
        validation_path, "Validation"
    )

    train_columns = tuple(X_train.columns)
    validation_columns = tuple(X_validation.columns)
    if train_columns != validation_columns:
        raise ValueError(
            "Training and validation feature columns differ in name or order."
        )
    if set(train_track_ids) & set(validation_track_ids):
        raise ValueError("Training and validation contain overlapping track IDs.")

    classes = tuple(expected_classes)
    if len(classes) != 8 or len(set(classes)) != len(classes):
        raise ValueError("Exactly eight unique expected genre classes are required.")
    for split_name, labels in (
        ("Training", y_train),
        ("Validation", y_validation),
    ):
        observed = set(labels.unique())
        if observed != set(classes):
            raise ValueError(
                f"{split_name} labels differ from the expected classes; "
                f"missing={sorted(set(classes) - observed)}, "
                f"unexpected={sorted(observed - set(classes))}."
            )

    return TrainValidationData(
        X_train=X_train,
        y_train=y_train,
        X_validation=X_validation,
        y_validation=y_validation,
        feature_columns=train_columns,
        classes=classes,
        train_track_ids=train_track_ids,
        validation_track_ids=validation_track_ids,
    )
