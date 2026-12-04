"""Train and evaluate the approved Week 3 baseline classifiers."""

from __future__ import annotations

import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline

from artistpulse.modeling.dataset import load_train_validation
from artistpulse.modeling.evaluation import (
    classification_report_text,
    evaluate_predictions,
)
from artistpulse.modeling.pipelines import (
    make_dummy_classifier,
    make_logistic_regression_pipeline,
)
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

SEED = 42


def _save_baseline_charts(
    output_dir: Path,
    results: list[dict[str, Any]],
    classes: tuple[str, ...],
    logistic_metrics: dict[str, Any],
) -> list[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []

    model_names = [result["model"] for result in results]
    positions = np.arange(len(model_names))
    width = 0.36
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(
        positions - width / 2,
        [result["validation"]["accuracy"] for result in results],
        width,
        label="Accuracy",
    )
    axis.bar(
        positions + width / 2,
        [result["validation"]["macro_f1"] for result in results],
        width,
        label="Macro F1",
    )
    axis.set_xticks(positions, model_names)
    axis.set_ylim(0, 1)
    axis.set_ylabel("Validation score")
    axis.set_title("Baseline model comparison")
    axis.legend()
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    chart_path = output_dir / "baseline_model_comparison.png"
    figure.savefig(chart_path, dpi=160)
    plt.close(figure)
    created.append(chart_path.name)

    matrix = np.asarray(logistic_metrics["confusion_matrix"], dtype=int)
    figure, axis = plt.subplots(figsize=(9, 8))
    image = axis.imshow(matrix, interpolation="nearest", cmap="Blues")
    figure.colorbar(image, ax=axis, label="Track count")
    axis.set(
        xticks=np.arange(len(classes)),
        yticks=np.arange(len(classes)),
        xticklabels=classes,
        yticklabels=classes,
        xlabel="Predicted genre",
        ylabel="True genre",
        title="Logistic Regression validation confusion matrix",
    )
    plt.setp(axis.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
    threshold = matrix.max() / 2 if matrix.size else 0
    for row in range(matrix.shape[0]):
        for column in range(matrix.shape[1]):
            axis.text(
                column,
                row,
                str(matrix[row, column]),
                ha="center",
                va="center",
                color="white" if matrix[row, column] > threshold else "black",
                fontsize=8,
            )
    figure.tight_layout()
    chart_path = output_dir / "logistic_regression_validation_confusion_matrix.png"
    figure.savefig(chart_path, dpi=160)
    plt.close(figure)
    created.append(chart_path.name)

    f1_values = [logistic_metrics["per_class"][label]["f1"] for label in classes]
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.barh(classes, f1_values, color="#4c78a8")
    axis.set_xlim(0, 1)
    axis.set_xlabel("F1 score")
    axis.set_title("Logistic Regression validation F1 by genre")
    axis.grid(axis="x", alpha=0.25)
    figure.tight_layout()
    chart_path = output_dir / "logistic_regression_per_class_f1.png"
    figure.savefig(chart_path, dpi=160)
    plt.close(figure)
    created.append(chart_path.name)
    return created


def _report_markdown(
    data: Any,
    results: list[dict[str, Any]],
    classification_reports: dict[str, str],
    artifacts: dict[str, Any],
) -> str:
    rows = []
    for result in results:
        train_metrics = result["training"]
        val_metrics = result["validation"]
        rows.append(
            "| {model} | {train_acc:.4f} | {val_acc:.4f} | {precision:.4f} | "
            "{recall:.4f} | {macro_f1:.4f} | {weighted_f1:.4f} | "
            "{train_time:.3f} | {predict_time:.3f} |".format(
                model=result["model"],
                train_acc=train_metrics["accuracy"],
                val_acc=val_metrics["accuracy"],
                precision=val_metrics["macro_precision"],
                recall=val_metrics["macro_recall"],
                macro_f1=val_metrics["macro_f1"],
                weighted_f1=val_metrics["weighted_f1"],
                train_time=result["training_time_sec"],
                predict_time=result["prediction_time_sec"],
            )
        )
    sections = [
        "# Week 3 Baseline Classification",
        "",
        f"- Generated UTC: {artifacts['generated_at_utc']}",
        "- Dataset files read: training and validation feature CSVs only; test data was not opened.",
        f"- Successful rows: train {len(data.y_train):,}; validation {len(data.y_validation):,}.",
        f"- Feature dimensions: {len(data.feature_columns)}.",
        f"- Classes: {', '.join(data.classes)}.",
        "- Training class distribution: "
        + ", ".join(
            f"{genre} {int(count)}"
            for genre, count in data.y_train.value_counts().sort_index().items()
        ),
        f"- Python {platform.python_version()}, scikit-learn {sklearn.__version__}; seed {SEED}.",
        "",
        "## Model configurations",
        "",
        "- Dummy: `DummyClassifier(strategy='most_frequent', random_state=42)`.",
        "- Logistic Regression: `StandardScaler -> LogisticRegression(solver='lbfgs', "
        "max_iter=2000, random_state=42, class_weight=None)`.",
        "- Scaling is fitted inside the Pipeline using training data only. The installed "
        "scikit-learn version automatically uses multinomial fitting with `lbfgs`; the "
        "deprecated `multi_class` parameter is not set.",
        "- No class weighting was used because training class counts are nearly balanced.",
        "",
        "## Results",
        "",
        "| Model | Train accuracy | Validation accuracy | Validation macro precision | "
        "Validation macro recall | Validation macro F1 | Validation weighted F1 | "
        "Fit seconds | Validation predict seconds |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        *rows,
        "",
        "Macro F1 computes F1 separately for each genre and then gives all eight genres "
        "equal weight. Weighted F1 also averages per-class F1, but weights each genre "
        "by its number of validation examples. Macro F1 therefore makes performance on "
        "less frequent genres visible instead of allowing larger classes to dominate.",
        "",
        "## Classification reports",
        "",
    ]
    for model_name, report in classification_reports.items():
        sections.extend([f"### {model_name}", "", "```text", report.rstrip(), "```", ""])
    sections.extend(
        [
            "## Logistic Regression validation confusion matrix",
            "",
            "Rows are true genres and columns are predicted genres; diagonal cells are correct predictions.",
            "",
            "| True \\ Predicted | " + " | ".join(data.classes) + " |",
            "|---|" + "---:|" * len(data.classes),
        ]
    )
    matrix = results[1]["validation"]["confusion_matrix"]
    sections.extend(
        f"| {genre} | " + " | ".join(str(value) for value in row) + " |"
        for genre, row in zip(data.classes, matrix)
    )
    sections.extend(
        [
            "",
            "## Interpretation",
            "",
            f"- The majority-class Dummy baseline reaches validation accuracy "
            f"{results[0]['validation']['accuracy']:.4f} and macro F1 "
            f"{results[0]['validation']['macro_f1']:.4f}. Its predictions are limited "
            "to one genre, so it is a minimum reference rather than a useful classifier.",
            f"- Logistic Regression reaches validation accuracy "
            f"{results[1]['validation']['accuracy']:.4f} and macro F1 "
            f"{results[1]['validation']['macro_f1']:.4f}. Its train-to-validation "
            f"accuracy gap is {results[1]['training']['accuracy'] - results[1]['validation']['accuracy']:.4f}.",
            "- These are baseline results only. Random Forest, SVM, tuning, explainability, "
            "and any final test evaluation are intentionally deferred.",
            "",
            "## Output files",
            "",
            "- `experiments/week3_model_results.csv`",
            "- `experiments/week3_model_results.json`",
            "- `reports/week3/visualizations/baseline_model_comparison.png`",
            "- `reports/week3/visualizations/logistic_regression_validation_confusion_matrix.png`",
            "- `reports/week3/visualizations/logistic_regression_per_class_f1.png`",
            "- `logs/week3_baseline_classification.log`",
            "",
        ]
    )
    return "\n".join(sections)


def _model_configuration(model: Any) -> dict[str, Any]:
    if isinstance(model, Pipeline):
        classifier = model.named_steps["classifier"]
        return {
            "pipeline": ["StandardScaler", "LogisticRegression"],
            "solver": classifier.solver,
            "max_iter": classifier.max_iter,
            "random_state": classifier.random_state,
            "class_weight": classifier.class_weight,
        }
    return {
        "estimator": type(model).__name__,
        "strategy": model.strategy,
        "random_state": model.random_state,
    }


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    processed_dir = resolve_path(cfg, "processed_dir")
    train_path = processed_dir / "fma_train_features.csv"
    validation_path = processed_dir / "fma_val_features.csv"
    output_dir = root / "reports" / "week3"
    visualization_dir = output_dir / "visualizations"
    experiments_dir = root / "experiments"
    log_path = root / "logs" / "week3_baseline_classification.log"
    result_csv = experiments_dir / "week3_model_results.csv"
    result_json = experiments_dir / "week3_model_results.json"
    report_path = output_dir / "baseline_results.md"
    chart_paths = (
        visualization_dir / "baseline_model_comparison.png",
        visualization_dir / "logistic_regression_validation_confusion_matrix.png",
        visualization_dir / "logistic_regression_per_class_f1.png",
    )
    targets = (result_csv, result_json, report_path, log_path, *chart_paths)
    existing = [str(path) for path in targets if path.exists()]
    if existing:
        raise FileExistsError(
            "Refusing to overwrite existing Week 3 baseline outputs: "
            + ", ".join(existing)
        )

    logger = setup_logging(
        "artistpulse.week3.baseline",
        cfg["logging"]["level"],
        log_path,
    )
    data = load_train_validation(train_path, validation_path)
    logger.info(
        "Loaded %d successful training and %d successful validation rows with %d features.",
        len(data.y_train),
        len(data.y_validation),
        len(data.feature_columns),
    )

    models = [
        ("DummyClassifier", make_dummy_classifier(SEED)),
        ("LogisticRegression", make_logistic_regression_pipeline(SEED)),
    ]
    results: list[dict[str, Any]] = []
    classification_reports: dict[str, str] = {}
    logistic_validation_metrics: dict[str, Any] | None = None
    for model_name, model in models:
        fit_started = time.perf_counter()
        model.fit(data.X_train, data.y_train)
        fit_time = time.perf_counter() - fit_started

        train_started = time.perf_counter()
        train_predictions = model.predict(data.X_train)
        train_prediction_time = time.perf_counter() - train_started
        validation_started = time.perf_counter()
        validation_predictions = model.predict(data.X_validation)
        validation_prediction_time = time.perf_counter() - validation_started

        train_metrics = evaluate_predictions(
            data.y_train, train_predictions, data.classes
        )
        validation_metrics = evaluate_predictions(
            data.y_validation, validation_predictions, data.classes
        )
        results.append(
            {
                "model": model_name,
                "configuration": _model_configuration(model),
                "training_time_sec": fit_time,
                "training_prediction_time_sec": train_prediction_time,
                "prediction_time_sec": validation_prediction_time,
                "training": train_metrics,
                "validation": validation_metrics,
            }
        )
        classification_reports[model_name] = classification_report_text(
            data.y_validation, validation_predictions, data.classes
        )
        logger.info(
            "%s: validation accuracy=%.4f macro_f1=%.4f fit=%.3fs predict=%.3fs",
            model_name,
            validation_metrics["accuracy"],
            validation_metrics["macro_f1"],
            fit_time,
            validation_prediction_time,
        )
        if model_name == "LogisticRegression":
            logistic_validation_metrics = validation_metrics

    if logistic_validation_metrics is None:
        raise RuntimeError("Logistic Regression baseline did not produce validation metrics.")
    visualization_files = _save_baseline_charts(
        visualization_dir,
        results,
        data.classes,
        logistic_validation_metrics,
    )
    generated_at = datetime.now(timezone.utc).isoformat()
    payload = {
        "phase": "week3_phase2_baselines",
        "generated_at_utc": generated_at,
        "seed": SEED,
        "data_sources": {
            "train": str(train_path.relative_to(root)),
            "validation": str(validation_path.relative_to(root)),
            "test_loaded": False,
        },
        "dataset": {
            "train_successful_rows": len(data.y_train),
            "validation_successful_rows": len(data.y_validation),
            "feature_count": len(data.feature_columns),
            "feature_columns": list(data.feature_columns),
            "classes": list(data.classes),
            "train_class_counts": {
                str(label): int(count)
                for label, count in data.y_train.value_counts().sort_index().items()
            },
            "validation_class_counts": {
                str(label): int(count)
                for label, count in data.y_validation.value_counts().sort_index().items()
            },
            "failed_train_rows_excluded": 1,
        },
        "environment": {
            "python": sys.version,
            "scikit_learn": sklearn.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "models": results,
        "classification_reports": classification_reports,
        "visualizations": visualization_files,
        "test_data_used": False,
    }
    experiments_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    result_csv.write_text(
        pd.DataFrame(
            [
                {
                    "model": result["model"],
                    "training_accuracy": result["training"]["accuracy"],
                    "validation_accuracy": result["validation"]["accuracy"],
                    "validation_macro_precision": result["validation"]["macro_precision"],
                    "validation_macro_recall": result["validation"]["macro_recall"],
                    "validation_macro_f1": result["validation"]["macro_f1"],
                    "validation_weighted_f1": result["validation"]["weighted_f1"],
                    "training_time_sec": result["training_time_sec"],
                    "training_prediction_time_sec": result[
                        "training_prediction_time_sec"
                    ],
                    "validation_prediction_time_sec": result["prediction_time_sec"],
                }
                for result in results
            ]
        ).to_csv(index=False, float_format="%.10g", lineterminator="\n"),
        encoding="utf-8",
    )
    result_json.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    report_path.write_text(
        _report_markdown(data, results, classification_reports, payload),
        encoding="utf-8",
    )
    logger.info("Saved baseline results, report, and %d visualizations.", len(visualization_files))
    print(
        pd.DataFrame(
            [
                {
                    "model": result["model"],
                    "train_accuracy": result["training"]["accuracy"],
                    "validation_accuracy": result["validation"]["accuracy"],
                    "validation_macro_f1": result["validation"]["macro_f1"],
                    "validation_weighted_f1": result["validation"]["weighted_f1"],
                    "fit_seconds": result["training_time_sec"],
                    "validation_prediction_seconds": result["prediction_time_sec"],
                }
                for result in results
            ]
        ).to_string(index=False)
    )


if __name__ == "__main__":
    main()
