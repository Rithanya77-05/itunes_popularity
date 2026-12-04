"""Tests for persisted model loading and strict feature-only inference."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest
from joblib import dump

from artistpulse.modeling.dataset import EXPECTED_GENRES
from artistpulse.modeling.inference import (
    load_genre_model,
    predict_from_csv,
    predict_genres,
)
from artistpulse.modeling.pipelines import make_model

FEATURES = [f"feature_{index}" for index in range(75)]


def _saved_model(tmp_path):
    rng = np.random.default_rng(42)
    X = pd.DataFrame(rng.normal(size=(16, 75)), columns=FEATURES)
    y = pd.Series([EXPECTED_GENRES[index % 8] for index in range(16)])
    model = make_model("DummyClassifier", seed=42).fit(X, y)
    model_path = tmp_path / "model.joblib"
    metadata_path = tmp_path / "metadata.json"
    dump(model, model_path)
    metadata_path.write_text(
        json.dumps(
            {
                "feature_columns": FEATURES,
                "class_names": list(EXPECTED_GENRES),
                "feature_count": 75,
            }
        ),
        encoding="utf-8",
    )
    return model_path, metadata_path


def test_model_loader_accepts_configured_class_count_and_feature_schema(tmp_path):
    classes = [
        "Classical",
        "Electronic",
        "Experimental",
        "Folk",
        "Hip-Hop",
        "Instrumental",
        "International",
        "Jazz",
        "Pop",
        "Rock",
    ]
    rng = np.random.default_rng(42)
    X = pd.DataFrame(rng.normal(size=(30, 75)), columns=FEATURES)
    y = pd.Series([classes[index % len(classes)] for index in range(len(X))])
    model_path = tmp_path / "ten_class_model.joblib"
    metadata_path = tmp_path / "ten_class_metadata.json"
    dump(make_model("DummyClassifier", seed=42).fit(X, y), model_path)
    metadata_path.write_text(
        json.dumps(
            {
                "feature_columns": FEATURES,
                "feature_count": len(FEATURES),
                "class_names": classes,
            }
        ),
        encoding="utf-8",
    )

    model, metadata = load_genre_model(model_path, metadata_path)

    assert tuple(model.classes_) == tuple(metadata["class_names"])


def test_svc_without_probability_estimation_returns_no_probability_columns():
    rng = np.random.default_rng(42)
    X = pd.DataFrame(rng.normal(size=(24, 75)), columns=FEATURES)
    y = pd.Series([EXPECTED_GENRES[index % 8] for index in range(len(X))])
    model = make_model("RBFSVM", seed=42).fit(X, y)
    metadata = {
        "feature_columns": FEATURES,
        "class_names": list(model.classes_),
        "probabilities_available": False,
    }

    result = predict_genres(model, metadata, X.iloc[:1])

    assert result.loc[0, "predicted_genre"] in EXPECTED_GENRES
    assert not any(column.startswith("probability_") for column in result.columns)


def test_serialization_single_prediction_probabilities_and_batch_csv(tmp_path):
    model_path, metadata_path = _saved_model(tmp_path)
    model, metadata = load_genre_model(model_path, metadata_path)
    row = {name: 0.25 for name in FEATURES}
    result = predict_genres(model, metadata, row)

    assert len(result) == 1
    assert result.loc[0, "predicted_genre"] in EXPECTED_GENRES
    probability_columns = [column for column in result if column.startswith("probability_")]
    assert len(probability_columns) == 8
    assert np.isclose(result[probability_columns].sum(axis=1).iloc[0], 1.0)

    batch = pd.DataFrame(
        [{"track_id": 123, **row}, {"track_id": 456, **row}],
        columns=["track_id", *FEATURES],
    )
    input_path = tmp_path / "sample.csv"
    batch.to_csv(input_path, index=False)
    predictions = predict_from_csv(input_path, model, metadata)
    assert predictions["track_id"].tolist() == [123, 456]
    assert len(predictions) == 2


@pytest.mark.parametrize(
    "change, error, message",
    [
        ("missing", ValueError, "schema"),
        ("extra", ValueError, "schema"),
        ("order", ValueError, "schema"),
        ("nan", ValueError, "missing or infinite"),
        ("infinite", ValueError, "missing or infinite"),
        ("string", TypeError, "numeric"),
    ],
)
def test_inference_rejects_invalid_feature_input(tmp_path, change, error, message):
    model_path, metadata_path = _saved_model(tmp_path)
    model, metadata = load_genre_model(model_path, metadata_path)
    frame = pd.DataFrame([{name: 0.5 for name in FEATURES}])
    if change == "missing":
        frame = frame.drop(columns=FEATURES[0])
    elif change == "extra":
        frame["unexpected"] = 1.0
    elif change == "order":
        frame = frame.loc[:, list(reversed(FEATURES))]
    elif change == "nan":
        frame.loc[0, FEATURES[0]] = np.nan
    elif change == "infinite":
        frame.loc[0, FEATURES[0]] = np.inf
    elif change == "string":
        frame[FEATURES[0]] = "not numeric"

    with pytest.raises(error, match=message):
        predict_genres(model, metadata, frame)
