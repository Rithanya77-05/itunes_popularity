"""Tests for Week 3 metric calculations."""

from __future__ import annotations

import numpy as np

from artistpulse.modeling.evaluation import evaluate_predictions


def test_evaluate_predictions_returns_expected_metrics_and_matrix():
    labels = ("A", "B", "C")
    truth = ["A", "A", "B", "B", "C", "C"]
    predicted = ["A", "B", "B", "B", "A", "C"]

    result = evaluate_predictions(truth, predicted, labels)

    assert result["accuracy"] == 4 / 6
    assert result["macro_precision"] == np.mean([0.5, 2 / 3, 1.0])
    assert result["macro_recall"] == np.mean([0.5, 1.0, 0.5])
    assert result["macro_f1"] == np.mean([0.5, 0.8, 2 / 3])
    assert result["confusion_matrix"] == [[1, 1, 0], [0, 2, 0], [1, 0, 1]]
    assert set(result["per_class"]) == set(labels)
    assert result["per_class"]["C"]["support"] == 2


def test_evaluate_predictions_assigns_zero_metrics_for_unpredicted_class():
    result = evaluate_predictions(["A", "B"], ["A", "A"], ("A", "B"))

    assert result["per_class"]["B"]["precision"] == 0
    assert result["per_class"]["B"]["recall"] == 0
    assert result["per_class"]["B"]["f1"] == 0
