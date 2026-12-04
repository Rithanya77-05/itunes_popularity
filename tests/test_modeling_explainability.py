"""Tests for feature importance schema and value validation."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier

from artistpulse.modeling.dataset import EXPECTED_GENRES
from artistpulse.modeling.explainability import (
    logistic_regression_coefficients,
    random_forest_importance,
    validation_permutation_importance,
)
from artistpulse.modeling.pipelines import make_logistic_regression_pipeline


def _synthetic_data():
    rng = np.random.default_rng(42)
    X = pd.DataFrame(rng.normal(size=(80, 5)), columns=[f"f{n}" for n in range(5)])
    y = pd.Series([EXPECTED_GENRES[index % 8] for index in range(80)])
    return X, y


def test_random_forest_importance_matches_feature_schema():
    X, y = _synthetic_data()
    model = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)

    result = random_forest_importance(model, list(X.columns))

    assert set(result["feature"]) == set(X.columns)
    assert np.isfinite(result["importance"]).all()
    assert (result["importance"] >= 0).all()


def test_logistic_coefficients_are_signed_and_per_class():
    X, y = _synthetic_data()
    model = make_logistic_regression_pipeline().fit(X, y)

    result = logistic_regression_coefficients(
        model.named_steps["classifier"],
        list(X.columns),
        EXPECTED_GENRES,
    )

    assert len(result) == 40
    assert set(result["class_label"]) == set(EXPECTED_GENRES)
    assert set(result["feature"]) == set(X.columns)
    assert np.isfinite(result["importance"]).all()


def test_validation_permutation_importance_checks_feature_order():
    X, y = _synthetic_data()
    model = RandomForestClassifier(n_estimators=5, random_state=42).fit(X, y)
    result = validation_permutation_importance(
        model, X, y, tuple(X.columns), repeats=2
    )

    assert len(result) == X.shape[1]
    assert set(result["feature"]) == set(X.columns)
    assert np.isfinite(result["importance"]).all()
    with pytest.raises(ValueError, match="columns"):
        validation_permutation_importance(
            model, X.loc[:, list(reversed(X.columns))], y, tuple(X.columns), repeats=1
        )
