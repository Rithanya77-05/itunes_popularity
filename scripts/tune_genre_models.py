"""Run a controlled Phase 4 parameter comparison on train/validation only."""

from __future__ import annotations

import json
import logging
import time
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning

from artistpulse.modeling.dataset import load_train_validation
from artistpulse.modeling.evaluation import evaluate_predictions
from artistpulse.modeling.pipelines import make_model
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

SEED = 42
SEARCHES: tuple[tuple[str, str, dict[str, Any]], ...] = (
    (
        "LogisticRegression",
        "C=0.1",
        {"C": 0.1},
    ),
    (
        "LogisticRegression",
        "C=10",
        {"C": 10.0},
    ),
    (
        "RandomForest",
        "regularized-200",
        {
            "n_estimators": 200,
            "max_depth": 15,
            "min_samples_split": 5,
            "min_samples_leaf": 2,
            "max_features": "sqrt",
        },
    ),
    (
        "RandomForest",
        "larger-500",
        {
            "n_estimators": 500,
            "max_depth": 25,
            "min_samples_split": 2,
            "min_samples_leaf": 1,
            "max_features": 0.5,
        },
    ),
    ("LinearSVM", "C=0.1", {"C": 0.1}),
    ("LinearSVM", "C=10", {"C": 10.0}),
    ("RBFSVM", "C=0.1-gamma=scale", {"C": 0.1, "gamma": "scale"}),
    ("RBFSVM", "C=10-gamma=scale", {"C": 10.0, "gamma": "scale"}),
    ("RBFSVM", "C=1-gamma=0.01", {"C": 1.0, "gamma": 0.01}),
    ("RBFSVM", "C=1-gamma=0.1", {"C": 1.0, "gamma": 0.1}),
)


def _fit_candidate(
    model_name: str,
    variant: str,
    parameters: dict[str, Any],
    data: Any,
    logger: logging.Logger,
) -> dict[str, Any]:
    model = make_model(model_name, parameters, seed=SEED)
    warning_messages: list[str] = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        start = time.perf_counter()
        model.fit(data.X_train, data.y_train)
        fit_seconds = time.perf_counter() - start
    for warning in caught:
        message = f"{warning.category.__name__}: {warning.message}"
        warning_messages.append(message)
        logger.warning("%s/%s warning: %s", model_name, variant, message)
        if issubclass(warning.category, ConvergenceWarning):
            logger.error(
                "%s/%s did not converge; score is recorded but not treated as a "
                "reliable candidate.",
                model_name,
                variant,
            )

    start = time.perf_counter()
    train_prediction = model.predict(data.X_train)
    train_predict_seconds = time.perf_counter() - start
    start = time.perf_counter()
    validation_prediction = model.predict(data.X_validation)
    validation_predict_seconds = time.perf_counter() - start
    return {
        "model": model_name,
        "variant": variant,
        "parameters": parameters,
        "configuration": _serializable_configuration(model),
        "training_time_sec": fit_seconds,
        "training_prediction_time_sec": train_predict_seconds,
        "validation_prediction_time_sec": validation_predict_seconds,
        "warnings": warning_messages,
        "converged": not any(
            item.startswith("ConvergenceWarning") for item in warning_messages
        ),
        "training": evaluate_predictions(
            data.y_train, train_prediction, data.classes
        ),
        "validation": evaluate_predictions(
            data.y_validation, validation_prediction, data.classes
        ),
    }


def _serializable_configuration(model: Any) -> dict[str, Any]:
    if hasattr(model, "named_steps"):
        estimator = model.named_steps["classifier"]
        return {
            "pipeline": [name for name, _ in model.steps],
            "estimator": type(estimator).__name__,
            "parameters": {
                key: value
                for key, value in estimator.get_params(deep=False).items()
                if key
                in {
                    "C",
                    "class_weight",
                    "dual",
                    "gamma",
                    "kernel",
                    "max_iter",
                    "random_state",
                    "solver",
                }
            },
        }
    return {
        "estimator": type(model).__name__,
        "parameters": {
            key: value
            for key, value in model.get_params(deep=False).items()
            if key
            in {
                "class_weight",
                "max_depth",
                "max_features",
                "min_samples_leaf",
                "min_samples_split",
                "n_estimators",
                "n_jobs",
                "random_state",
            }
        },
    }


def _save_chart(records: list[dict[str, Any]], path: Path) -> None:
    labels = [f"{item['model']}\n{item['variant']}" for item in records]
    values = [item["validation"]["macro_f1"] for item in records]
    figure, axis = plt.subplots(figsize=(12, 6))
    axis.bar(labels, values, color="#4c78a8")
    axis.set_ylim(0, 1)
    axis.set_ylabel("Validation macro F1")
    axis.set_title("Phase 4 controlled hyperparameter comparison")
    axis.tick_params(axis="x", labelsize=8)
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    figure.savefig(path, dpi=160)
    plt.close(figure)


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    processed = resolve_path(cfg, "processed_dir")
    experiments = root / "experiments"
    reports = root / "reports" / "week3"
    figures = reports / "visualizations"
    results_csv = experiments / "week3_hyperparameter_results.csv"
    results_json = experiments / "week3_hyperparameter_results.json"
    report_path = reports / "hyperparameter_optimization.md"
    log_path = root / "logs" / "week3_hyperparameter_optimization.log"
    chart_path = figures / "phase4_hyperparameter_comparison.png"
    targets = (results_csv, results_json, report_path, log_path, chart_path)
    existing = [str(path) for path in targets if path.exists()]
    if existing:
        raise FileExistsError("Refusing to overwrite Phase 4 outputs: " + ", ".join(existing))

    logger = setup_logging(
        "artistpulse.week3.tuning",
        cfg["logging"]["level"],
        log_path,
    )
    data = load_train_validation(
        processed / "fma_train_features.csv",
        processed / "fma_val_features.csv",
    )
    records = []
    for model_name, variant, parameters in SEARCHES:
        record = _fit_candidate(
            model_name, variant, parameters, data, logger
        )
        records.append(record)
        logger.info(
            "%s/%s: val macro F1=%.4f, fit %.2fs, predict %.3fs",
            model_name,
            variant,
            record["validation"]["macro_f1"],
            record["training_time_sec"],
            record["validation_prediction_time_sec"],
        )

    figures.mkdir(parents=True, exist_ok=True)
    experiments.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    _save_chart(records, chart_path)
    payload = {
        "phase": "week3_phase4_hyperparameter_comparison",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": SEED,
        "test_data_used": False,
        "train_rows": len(data.y_train),
        "validation_rows": len(data.y_validation),
        "feature_count": len(data.feature_columns),
        "feature_columns": list(data.feature_columns),
        "classes": list(data.classes),
        "search_method": (
            "Small prespecified configurations fit on training data and ranked by "
            "validation macro F1; validation was not used for preprocessing fits."
        ),
        "tested_candidates": records,
        "visualization": chart_path.name,
    }
    results_csv.write_text(
        pd.DataFrame(
            [
                {
                    "model": item["model"],
                    "variant": item["variant"],
                    "parameters": json.dumps(item["parameters"], sort_keys=True),
                    "training_accuracy": item["training"]["accuracy"],
                    "validation_accuracy": item["validation"]["accuracy"],
                    "validation_macro_precision": item["validation"]["macro_precision"],
                    "validation_macro_recall": item["validation"]["macro_recall"],
                    "validation_macro_f1": item["validation"]["macro_f1"],
                    "validation_weighted_f1": item["validation"]["weighted_f1"],
                    "training_time_sec": item["training_time_sec"],
                    "validation_prediction_time_sec": item[
                        "validation_prediction_time_sec"
                    ],
                    "converged": item["converged"],
                }
                for item in records
            ]
        ).to_csv(index=False, float_format="%.10g", lineterminator="\n"),
        encoding="utf-8",
    )
    results_json.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    ranking = sorted(
        records,
        key=lambda item: (
            item["converged"],
            item["validation"]["macro_f1"],
        ),
        reverse=True,
    )
    rows = [
        "| Model | Variant | Parameters | Validation macro F1 | Validation accuracy | Train accuracy | Fit s | Predict s | Warnings |",
        "|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for item in ranking:
        rows.append(
            f"| {item['model']} | {item['variant']} | "
            f"`{json.dumps(item['parameters'], sort_keys=True)}` | "
            f"{item['validation']['macro_f1']:.4f} | "
            f"{item['validation']['accuracy']:.4f} | "
            f"{item['training']['accuracy']:.4f} | "
            f"{item['training_time_sec']:.2f} | "
            f"{item['validation_prediction_time_sec']:.3f} | "
            f"{'; '.join(item['warnings']) or 'None'} |"
        )
    report = [
        "# Week 3 Phase 4 — Controlled Hyperparameter Comparison",
        "",
        "- Fit rows: training only (2,138 successful tracks); validation rows: 429.",
        "- The test dataset was not opened. All preprocessing remains in model pipelines.",
        "- Candidate selection metric: validation macro F1.",
        "- Search was deliberately limited to ten prespecified candidates after Phase 3 "
        "showed that RBF SVM led validation macro F1, Random Forest overfit heavily, and "
        "the linear models were faster but scored lower.",
        "",
        "## Tested candidates",
        "",
        *rows,
        "",
        "The `converged` column records convergence-warning status. Any convergence "
        "warning is surfaced and candidates with warnings are not considered reliable.",
        "",
        "## Runtime and interpretation",
        "",
        "RBF SVM has a higher prediction cost than the linear models; Random Forest "
        "has higher fit and prediction cost and its train/validation accuracy gap must "
        "be considered. Changes in C or gamma trade margin complexity against fit; the "
        "chosen configuration should be judged by score stability and cost, not by a "
        "tiny validation improvement alone.",
        "",
        "The chart is `reports/week3/visualizations/phase4_hyperparameter_comparison.png`.",
        "",
        "No explainability calculation or final model selection is recorded in this report.",
        "",
    ]
    report_path.write_text("\n".join(report), encoding="utf-8")
    print(pd.read_csv(results_csv).sort_values("validation_macro_f1", ascending=False).to_string(index=False))


if __name__ == "__main__":
    main()
