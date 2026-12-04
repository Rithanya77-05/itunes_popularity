"""Compare the Phase 3 genre classifiers using train/validation data only."""

from __future__ import annotations

import json
import logging
import platform
import sys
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
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.pipeline import Pipeline

from artistpulse.modeling.dataset import load_train_validation
from artistpulse.modeling.evaluation import (
    classification_report_text,
    evaluate_predictions,
)
from artistpulse.modeling.pipelines import make_model
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

SEED = 42
MODEL_NAMES = (
    "DummyClassifier",
    "LogisticRegression",
    "RandomForest",
    "LinearSVM",
    "RBFSVM",
)


def _phase2_results(path: Path) -> dict[str, dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("test_data_used") is not False:
        raise ValueError("Phase 2 results do not affirm test-set isolation.")
    results = {item["model"]: item for item in payload.get("models", [])}
    expected = {"DummyClassifier", "LogisticRegression"}
    if not expected.issubset(results):
        raise ValueError("Phase 2 results are missing baseline model records.")
    return results


def _fit_evaluate(
    model_name: str,
    model: Any,
    data: Any,
    logger: logging.Logger,
) -> dict[str, Any]:
    warning_messages: list[str] = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fit_started = time.perf_counter()
        model.fit(data.X_train, data.y_train)
        fit_seconds = time.perf_counter() - fit_started
    for warning in caught:
        message = f"{warning.category.__name__}: {warning.message}"
        warning_messages.append(message)
        if issubclass(warning.category, ConvergenceWarning):
            logger.warning("%s convergence warning: %s", model_name, warning.message)
        else:
            logger.warning("%s emitted warning: %s", model_name, warning.message)

    start = time.perf_counter()
    train_predictions = model.predict(data.X_train)
    train_predict_seconds = time.perf_counter() - start
    start = time.perf_counter()
    validation_predictions = model.predict(data.X_validation)
    validation_predict_seconds = time.perf_counter() - start
    return {
        "model": model_name,
        "configuration": _configuration(model),
        "training_time_sec": fit_seconds,
        "training_prediction_time_sec": train_predict_seconds,
        "prediction_time_sec": validation_predict_seconds,
        "warnings": warning_messages,
        "training": evaluate_predictions(
            data.y_train, train_predictions, data.classes
        ),
        "validation": evaluate_predictions(
            data.y_validation, validation_predictions, data.classes
        ),
        "validation_classification_report": classification_report_text(
            data.y_validation, validation_predictions, data.classes
        ),
    }


def _configuration(model: Any) -> dict[str, Any]:
    if isinstance(model, Pipeline):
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
                    "max_leaf_nodes",
                    "max_samples",
                    "max_depth",
                    "max_features",
                    "max_iter",
                    "min_samples_leaf",
                    "min_samples_split",
                    "n_estimators",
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


def _comparison_charts(
    out_dir: Path,
    records: list[dict[str, Any]],
    classes: tuple[str, ...],
) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    names = [record["model"] for record in records]
    created: list[str] = []

    for metric, title, filename in (
        ("macro_f1", "Validation macro F1 comparison", "phase3_validation_macro_f1.png"),
        ("accuracy", "Validation accuracy comparison", "phase3_validation_accuracy.png"),
        ("training_time_sec", "Model fitting time", "phase3_training_time.png"),
    ):
        figure, axis = plt.subplots(figsize=(9, 5))
        if metric == "training_time_sec":
            values = [record[metric] for record in records]
            ylabel = "Seconds"
        else:
            values = [record["validation"][metric] for record in records]
            ylabel = metric.replace("_", " ").title()
        axis.bar(names, values, color="#4c78a8")
        axis.set_ylabel(ylabel)
        axis.set_title(title)
        axis.tick_params(axis="x", rotation=20)
        axis.grid(axis="y", alpha=0.25)
        figure.tight_layout()
        figure.savefig(out_dir / filename, dpi=160)
        plt.close(figure)
        created.append(filename)

    figure, axis = plt.subplots(figsize=(11, 6))
    x = np.arange(len(classes))
    width = 0.8 / len(records)
    for index, record in enumerate(records):
        scores = [record["validation"]["per_class"][label]["f1"] for label in classes]
        axis.bar(x + index * width, scores, width, label=record["model"])
    axis.set_xticks(x + width * (len(records) - 1) / 2, classes, rotation=30, ha="right")
    axis.set_ylabel("Validation F1")
    axis.set_ylim(0, 1)
    axis.set_title("Validation per-class F1 comparison")
    axis.legend(fontsize=8, ncol=2)
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    filename = "phase3_per_class_f1_comparison.png"
    figure.savefig(out_dir / filename, dpi=160)
    plt.close(figure)
    created.append(filename)

    figure, axes = plt.subplots(3, 2, figsize=(14, 17))
    for axis, record in zip(axes.flat, records):
        matrix = np.asarray(record["validation"]["confusion_matrix"])
        image = axis.imshow(matrix, interpolation="nearest", cmap="Blues")
        axis.set_title(record["model"])
        axis.set_xticks(np.arange(len(classes)), classes, rotation=90, fontsize=7)
        axis.set_yticks(np.arange(len(classes)), classes, fontsize=7)
        axis.set_xlabel("Predicted")
        axis.set_ylabel("True")
        for row in range(matrix.shape[0]):
            for column in range(matrix.shape[1]):
                axis.text(
                    column,
                    row,
                    str(matrix[row, column]),
                    ha="center",
                    va="center",
                    fontsize=5,
                    color="white" if matrix[row, column] > matrix.max() / 2 else "black",
                )
    axes.flat[-1].axis("off")
    figure.colorbar(image, ax=axes.ravel().tolist(), shrink=0.65, label="Tracks")
    figure.suptitle("Validation confusion matrices", fontsize=14)
    filename = "phase3_candidate_confusion_matrices.png"
    figure.savefig(out_dir / filename, dpi=160)
    plt.close(figure)
    created.append(filename)
    return created


def _report(records: list[dict[str, Any]], phase2_records: dict[str, Any]) -> str:
    ordered = [phase2_records["DummyClassifier"], phase2_records["LogisticRegression"]]
    ordered.extend(records)
    names = ["DummyClassifier", "LogisticRegression", "RandomForest", "LinearSVM", "RBFSVM"]
    lookup = {item["model"]: item for item in ordered}
    rows = []
    for name in names:
        item = lookup[name]
        train = item["training"]
        validation = item["validation"]
        fit_time = item["training_time_sec"]
        pred_time = item.get("prediction_time_sec", 0)
        rows.append(
            f"| {name} | {train['accuracy']:.4f} | {validation['accuracy']:.4f} | "
            f"{validation['macro_f1']:.4f} | {validation['weighted_f1']:.4f} | "
            f"{fit_time:.3f} | {pred_time:.3f} |"
        )
    best = max(ordered, key=lambda item: item["validation"]["macro_f1"])
    class_f1 = {
        genre: best["validation"]["per_class"][genre]["f1"]
        for genre in best["validation"]["per_class"]
    }
    easiest = max(class_f1, key=class_f1.get)
    hardest = min(class_f1, key=class_f1.get)
    logistic_f1 = phase2_records["LogisticRegression"]["validation"]["macro_f1"]
    nonlinear = [item for item in records if item["model"] in {"RandomForest", "RBFSVM"}]
    nonlinear_best = max(nonlinear, key=lambda item: item["validation"]["macro_f1"])
    nonlinear_note = (
        "The best nonlinear model improved on Logistic Regression."
        if nonlinear_best["validation"]["macro_f1"] > logistic_f1
        else "Neither nonlinear candidate exceeded the Logistic Regression baseline."
    )
    sections = [
        "# Week 3 Phase 3 — Model Comparison",
        "",
        "- Dataset: successful training and validation rows only; test data was not opened.",
        "- All models used the same 75 features and official artist-aware split.",
        "- Models were compared primarily by validation macro F1. No final winner is declared.",
        "",
        "## Comparison",
        "",
        "| Model | Train accuracy | Validation accuracy | Validation macro F1 | Validation weighted F1 | Fit seconds | Validation predict seconds |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *rows,
        "",
        "## Candidate interpretation",
        "",
        f"- Best Phase 3 validation macro F1: **{best['model']}** "
        f"({best['validation']['macro_f1']:.4f}). This is a validation leader, not the final selection.",
        f"- {nonlinear_note} The best nonlinear candidate is {nonlinear_best['model']} "
        f"at {nonlinear_best['validation']['macro_f1']:.4f}, compared with Logistic Regression "
        f"at {logistic_f1:.4f}.",
        f"- For the leading model, {easiest} was easiest (F1 {class_f1[easiest]:.3f}) and "
        f"{hardest} hardest (F1 {class_f1[hardest]:.3f}).",
        "- Compare training and validation accuracy before concluding that a higher score "
        "generalizes; a larger gap indicates greater overfitting risk.",
        "- Random Forest uses four workers and bounded depth. Linear SVM and RBF SVM use "
        "StandardScaler inside their pipelines. Training and validation timings are measured.",
        "",
        "## Validation classification reports",
        "",
    ]
    for item in records:
        sections.extend(
            [
                f"### {item['model']}",
                "",
                "```text",
                item["validation_classification_report"].rstrip(),
                "```",
                "",
                f"Configuration: `{json.dumps(item['configuration'], sort_keys=True)}`",
                f"Warnings: {item['warnings'] or 'None'}",
                "",
            ]
        )
    sections.extend(
        [
            "## Visualizations",
            "",
            "- `reports/week3/visualizations/phase3_validation_macro_f1.png`",
            "- `reports/week3/visualizations/phase3_validation_accuracy.png`",
            "- `reports/week3/visualizations/phase3_candidate_confusion_matrices.png`",
            "- `reports/week3/visualizations/phase3_per_class_f1_comparison.png`",
            "- `reports/week3/visualizations/phase3_training_time.png`",
            "",
            "No test-set predictions, hyperparameter tuning, or explainability analysis were performed in Phase 3.",
            "",
        ]
    )
    return "\n".join(sections)


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    processed = resolve_path(cfg, "processed_dir")
    experiments = root / "experiments"
    reports = root / "reports" / "week3"
    figures = reports / "visualizations"
    result_csv = experiments / "week3_model_comparison.csv"
    result_json = experiments / "week3_model_comparison.json"
    report_path = reports / "model_comparison.md"
    log_path = root / "logs" / "week3_model_comparison.log"
    chart_names = (
        "phase3_validation_macro_f1.png",
        "phase3_validation_accuracy.png",
        "phase3_training_time.png",
        "phase3_per_class_f1_comparison.png",
        "phase3_candidate_confusion_matrices.png",
    )
    targets = (
        result_csv,
        result_json,
        report_path,
        log_path,
        *(figures / name for name in chart_names),
    )
    existing = [str(path) for path in targets if path.exists()]
    if existing:
        raise FileExistsError("Refusing to overwrite Phase 3 outputs: " + ", ".join(existing))

    logger = setup_logging(
        "artistpulse.week3.comparison",
        cfg["logging"]["level"],
        log_path,
    )
    data = load_train_validation(
        processed / "fma_train_features.csv",
        processed / "fma_val_features.csv",
    )
    phase2_path = experiments / "week3_model_results.json"
    if not phase2_path.is_file():
        raise FileNotFoundError(f"Approved Phase 2 results not found: {phase2_path}")
    prior = _phase2_results(phase2_path)

    fitted_results = []
    for model_name in MODEL_NAMES[2:]:
        model = make_model(model_name, seed=SEED)
        result = _fit_evaluate(model_name, model, data, logger)
        fitted_results.append(result)
        logger.info(
            "%s: validation accuracy=%.4f macro_f1=%.4f fit=%.2fs predict=%.3fs",
            model_name,
            result["validation"]["accuracy"],
            result["validation"]["macro_f1"],
            result["training_time_sec"],
            result["prediction_time_sec"],
        )

    phase2_list = [prior["DummyClassifier"], prior["LogisticRegression"]]
    comparison = phase2_list + fitted_results
    visuals = _comparison_charts(figures, comparison, data.classes)
    payload = {
        "phase": "week3_phase3_model_comparison",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": SEED,
        "test_data_used": False,
        "data": {
            "train_rows": len(data.y_train),
            "validation_rows": len(data.y_validation),
            "feature_count": len(data.feature_columns),
            "feature_columns": list(data.feature_columns),
            "classes": list(data.classes),
            "test_file_read": False,
        },
        "environment": {
            "python": platform.python_version(),
            "scikit_learn": sklearn.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "models": comparison,
        "visualizations": visuals,
    }
    experiments.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    result_csv.write_text(
        pd.DataFrame(
            [
                {
                    "model": item["model"],
                    "training_accuracy": item["training"]["accuracy"],
                    "validation_accuracy": item["validation"]["accuracy"],
                    "validation_macro_precision": item["validation"]["macro_precision"],
                    "validation_macro_recall": item["validation"]["macro_recall"],
                    "validation_macro_f1": item["validation"]["macro_f1"],
                    "validation_weighted_f1": item["validation"]["weighted_f1"],
                    "training_time_sec": item["training_time_sec"],
                    "validation_prediction_time_sec": item["prediction_time_sec"],
                }
                for item in comparison
            ]
        ).to_csv(index=False, float_format="%.10g", lineterminator="\n"),
        encoding="utf-8",
    )
    result_json.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    report_path.write_text(_report(fitted_results, prior), encoding="utf-8")
    print(pd.read_csv(result_csv).to_string(index=False))


if __name__ == "__main__":
    main()
