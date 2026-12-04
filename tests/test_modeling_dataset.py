"""Tests for validated Week 3 dataset loading."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from artistpulse.modeling.dataset import (
    EXPECTED_GENRES,
    load_test_split,
    load_train_validation,
)


def _split_frame(track_ids: list[int], status: list[str] | None = None) -> pd.DataFrame:
    rows = []
    for index, track_id in enumerate(track_ids):
        row = {
            "track_id": track_id,
            "genre_top": EXPECTED_GENRES[index % len(EXPECTED_GENRES)],
            "extraction_status": "success" if status is None else status[index],
            "error_message": "",
        }
        row.update({f"feature_{feature}": float(index + feature) for feature in range(75)})
        if row["extraction_status"] == "failed":
            row["feature_0"] = np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def _write_eight_class_pair(tmp_path):
    train = _split_frame(list(range(1, 17)))
    validation = _split_frame(list(range(101, 109)))
    train_path = tmp_path / "train.csv"
    validation_path = tmp_path / "validation.csv"
    train.to_csv(train_path, index=False)
    validation.to_csv(validation_path, index=False)
    return train_path, validation_path


def test_loader_excludes_metadata_filters_failure_and_preserves_feature_order(tmp_path):
    train_path, validation_path = _write_eight_class_pair(tmp_path)
    train = pd.read_csv(train_path)
    train.loc[0, "extraction_status"] = "failed"
    train.loc[0, "feature_0"] = np.nan
    train.to_csv(train_path, index=False)

    loaded = load_train_validation(train_path, validation_path)

    assert loaded.X_train.shape == (15, 75)
    assert loaded.X_validation.shape == (8, 75)
    assert not set(("track_id", "genre_top", "extraction_status", "error_message")) & set(
        loaded.X_train.columns
    )
    assert loaded.feature_columns == tuple(f"feature_{index}" for index in range(75))
    assert 1 not in loaded.train_track_ids
    assert loaded.classes == EXPECTED_GENRES


def test_loader_rejects_mismatched_feature_order(tmp_path):
    train_path, validation_path = _write_eight_class_pair(tmp_path)
    validation = pd.read_csv(validation_path)
    columns = list(validation.columns)
    first, second = columns.index("feature_0"), columns.index("feature_1")
    columns[first], columns[second] = columns[second], columns[first]
    validation = validation.loc[:, columns]
    validation.to_csv(validation_path, index=False)

    with pytest.raises(ValueError, match="columns differ"):
        load_train_validation(train_path, validation_path)


def test_loader_rejects_nonfinite_values_and_duplicate_ids(tmp_path):
    train_path, validation_path = _write_eight_class_pair(tmp_path)
    validation = pd.read_csv(validation_path)
    validation.loc[0, "feature_5"] = np.inf
    validation.to_csv(validation_path, index=False)
    with pytest.raises(ValueError, match="missing or infinite"):
        load_train_validation(train_path, validation_path)

    validation.loc[0, "feature_5"] = 0.0
    validation.to_csv(validation_path, index=False)
    train = pd.read_csv(train_path)
    train.loc[1, "track_id"] = train.loc[0, "track_id"]
    train.to_csv(train_path, index=False)
    with pytest.raises(ValueError, match="duplicate track IDs"):
        load_train_validation(train_path, validation_path)


def test_loader_rejects_overlapping_tracks_and_missing_classes(tmp_path):
    train_path, validation_path = _write_eight_class_pair(tmp_path)
    validation = pd.read_csv(validation_path)
    validation.loc[0, "track_id"] = 1
    validation.to_csv(validation_path, index=False)
    with pytest.raises(ValueError, match="overlapping track IDs"):
        load_train_validation(train_path, validation_path)

    train_path, validation_path = _write_eight_class_pair(tmp_path)
    validation = pd.read_csv(validation_path)
    validation.loc[0, "genre_top"] = validation.loc[1, "genre_top"]
    validation.to_csv(validation_path, index=False)
    with pytest.raises(ValueError, match="labels differ"):
        load_train_validation(train_path, validation_path)


def test_loader_opens_only_the_supplied_train_and_validation_files(
    tmp_path, monkeypatch
):
    train_path, validation_path = _write_eight_class_pair(tmp_path)
    test_path = tmp_path / "test.csv"
    _split_frame(list(range(201, 209))).to_csv(test_path, index=False)
    read_csv = pd.read_csv
    opened_paths = []

    def tracking_read_csv(path, *args, **kwargs):
        opened_paths.append(str(path))
        return read_csv(path, *args, **kwargs)

    monkeypatch.setattr(pd, "read_csv", tracking_read_csv)
    load_train_validation(train_path, validation_path)

    assert opened_paths == [str(train_path), str(validation_path)]
    assert str(test_path) not in opened_paths


def test_final_test_loader_validates_against_training_feature_schema(tmp_path):
    test_path = tmp_path / "test.csv"
    _split_frame(list(range(301, 309))).to_csv(test_path, index=False)
    loaded = load_test_split(
        test_path,
        tuple(f"feature_{index}" for index in range(75)),
    )
    assert loaded.X.shape == (8, 75)
    assert loaded.y.nunique() == 8
    with pytest.raises(ValueError, match="feature columns"):
        load_test_split(test_path, tuple(reversed(loaded.X.columns)))
