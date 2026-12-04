"""Leakage-safe baseline classifier construction."""

from __future__ import annotations

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC, SVC


def make_dummy_classifier(seed: int = 42) -> DummyClassifier:
    """Create the most-frequent-class baseline."""
    return DummyClassifier(strategy="most_frequent", random_state=seed)


def make_logistic_regression_pipeline(seed: int = 42) -> Pipeline:
    """Create a scaler-plus-multiclass logistic regression pipeline.

    The installed scikit-learn's lbfgs solver uses multinomial fitting
    automatically for multiclass targets; no deprecated multi_class argument
    is passed.
    """
    return Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(
                    max_iter=2000,
                    random_state=seed,
                    class_weight=None,
                    solver="lbfgs",
                ),
            ),
        ]
    )


def make_model(
    model_name: str,
    parameters: dict[str, object] | None = None,
    seed: int = 42,
):
    """Build a reproducible Phase 3–5 classifier from a named configuration."""
    params = dict(parameters or {})
    if model_name == "DummyClassifier":
        return DummyClassifier(strategy="most_frequent", random_state=seed)
    if model_name == "LogisticRegression":
        return make_logistic_regression_pipeline(seed=seed).set_params(
            classifier__random_state=seed,
            **{f"classifier__{key}": value for key, value in params.items()},
        )
    if model_name == "RandomForest":
        defaults: dict[str, object] = {
            "n_estimators": 300,
            "max_depth": 20,
            "min_samples_split": 2,
            "min_samples_leaf": 1,
            "max_features": "sqrt",
            "class_weight": None,
            "n_jobs": 4,
            "random_state": seed,
        }
        defaults.update(params)
        return RandomForestClassifier(**defaults)
    if model_name == "LinearSVM":
        defaults = {
            "C": 1.0,
            "max_iter": 10000,
            "class_weight": None,
            "random_state": seed,
            "dual": "auto",
        }
        defaults.update(params)
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                ("classifier", LinearSVC(**defaults)),
            ]
        )
    if model_name == "RBFSVM":
        defaults = {
            "C": 1.0,
            "kernel": "rbf",
            "gamma": "scale",
            "class_weight": None,
            "random_state": seed,
            "cache_size": 512,
        }
        defaults.update(params)
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                ("classifier", SVC(**defaults)),
            ]
        )
    raise ValueError(f"Unknown genre model: {model_name}")
