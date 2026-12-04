"""Tests for leakage-safe baseline model construction."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.preprocessing import StandardScaler

from artistpulse.modeling.dataset import EXPECTED_GENRES
from artistpulse.modeling.pipelines import (
    make_dummy_classifier,
    make_logistic_regression_pipeline,
    make_model,
)


def _synthetic_training_data() -> tuple[pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(42)
    features = rng.normal(size=(80, 4))
    labels = pd.Series(
        [EXPECTED_GENRES[index % 8] for index in range(80)], name="genre_top"
    )
    return pd.DataFrame(features, columns=list("abcd")), labels


def test_logistic_pipeline_scales_from_training_data_and_is_reproducible():
    X_train, y_train = _synthetic_training_data()
    X_validation = pd.DataFrame(
        np.full((8, 4), 1000.0), columns=X_train.columns
    )
    model_one = make_logistic_regression_pipeline()
    model_two = make_logistic_regression_pipeline()

    model_one.fit(X_train, y_train)
    model_two.fit(X_train, y_train)

    scaler = model_one.named_steps["scaler"]
    assert isinstance(scaler, StandardScaler)
    np.testing.assert_allclose(scaler.mean_, X_train.mean().to_numpy())
    assert not np.allclose(scaler.mean_, X_validation.mean().to_numpy())
    np.testing.assert_array_equal(
        model_one.predict(X_validation),
        model_two.predict(X_validation),
    )


def test_dummy_uses_most_frequent_class_and_fixed_seed():
    model = make_dummy_classifier(seed=42)
    assert isinstance(model, DummyClassifier)
    assert model.strategy == "most_frequent"
    assert model.random_state == 42


def test_additional_model_factories_fit_reproducibly_on_eight_classes():
    X_train, y_train = _synthetic_training_data()
    X_validation = X_train.iloc[:8]
    for model_name, parameters in (
        ("RandomForest", {"n_estimators": 8, "max_depth": 4, "n_jobs": 1}),
        ("LinearSVM", {"max_iter": 1000}),
        ("RBFSVM", {"C": 1.0, "gamma": "scale"}),
    ):
        model_one = make_model(model_name, parameters, seed=42).fit(X_train, y_train)
        model_two = make_model(model_name, parameters, seed=42).fit(X_train, y_train)
        predictions_one = model_one.predict(X_validation)
        predictions_two = model_two.predict(X_validation)
        np.testing.assert_array_equal(predictions_one, predictions_two)
        assert set(model_one.classes_) == set(EXPECTED_GENRES)
