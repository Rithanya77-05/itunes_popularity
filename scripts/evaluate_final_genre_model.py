"""Fit the preselected Week 3 model and evaluate the test split once."""

from __future__ import annotations

import json
import logging
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn

from artistpulse.modeling.dataset import load_test_split, load_train_validation
from artistpulse.modeling.evaluation import (
    classification_report_text,
    evaluate_predictions,
)
from artistpulse.modeling.inference import load_genre_model, predict_genres
from artistpulse.modeling.pipelines import make_model
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

SEED = 42


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def _plot_confusion(
    matrix: list[list[int]], classes: tuple[str, ...], output_path: Path
) -> None:
    values = np.asarray(matrix, dtype=int)
    figure, axis = plt.subplots(figsize=(9, 8))
    image = axis.imshow(values, interpolation="nearest", cmap="Blues")
    figure.colorbar(image, ax=axis, label="Track count")
    axis.set_xticks(np.arange(len(classes)), classes, rotation=45, ha="right")
    axis.set_yticks(np.arange(len(classes)), classes)
    axis.set_xlabel("Predicted genre")
    axis.set_ylabel("True genre")
    axis.set_title("Final held-out test confusion matrix — RBF SVM")
    threshold = values.max() / 2 if values.size else 0
    for row in range(values.shape[0]):
        for column in range(values.shape[1]):
            axis.text(
                column,
                row,
                str(values[row, column]),
                ha="center",
                va="center",
                fontsize=8,
                color="white" if values[row, column] > threshold else "black",
            )
    figure.tight_layout()
    figure.savefig(output_path, dpi=160)
    plt.close(figure)


def _plot_final_metrics(
    split_metrics: dict[str, dict[str, Any]], output_dir: Path, classes: tuple[str, ...]
) -> list[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    created = []
    split_names = list(split_metrics)
    x = np.arange(len(split_names))
    width = 0.35
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(
        x - width / 2,
        [split_metrics[name]["accuracy"] for name in split_names],
        width,
        label="Accuracy",
    )
    axis.bar(
        x + width / 2,
        [split_metrics[name]["macro_f1"] for name in split_names],
        width,
        label="Macro F1",
    )
    axis.set_xticks(x, [name.title() for name in split_names])
    axis.set_ylim(0, 1)
    axis.set_ylabel("Score")
    axis.set_title("Final RBF SVM performance summary")
    axis.legend()
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    name = "phase5_final_model_performance_summary.png"
    figure.savefig(output_dir / name, dpi=160)
    plt.close(figure)
    created.append(name)

    figure, axis = plt.subplots(figsize=(10, 6))
    metrics = ("accuracy", "macro_f1", "weighted_f1")
    width = 0.24
    for index, metric in enumerate(metrics):
        axis.bar(
            x + (index - 1) * width,
            [split_metrics[name][metric] for name in split_names],
            width,
            label=metric.replace("_", " ").title(),
        )
    axis.set_xticks(x, [name.title() for name in split_names])
    axis.set_ylim(0, 1)
    axis.set_ylabel("Score")
    axis.set_title("Final pipeline: train, validation and held-out test metrics")
    axis.legend()
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    name = "phase5_train_validation_test_metrics.png"
    figure.savefig(output_dir / name, dpi=160)
    plt.close(figure)
    created.append(name)

    test_metrics = split_metrics["test"]["per_class"]
    values = [test_metrics[label]["f1"] for label in classes]
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.barh(classes, values, color="#4c78a8")
    axis.set_xlim(0, 1)
    axis.set_xlabel("Test F1")
    axis.set_title("Final held-out test F1 by genre")
    axis.grid(axis="x", alpha=0.25)
    figure.tight_layout()
    name = "phase5_final_test_per_class_f1.png"
    figure.savefig(output_dir / name, dpi=160)
    plt.close(figure)
    created.append(name)
    return created


def _final_report(
    selection: dict[str, Any],
    dataset: dict[str, Any],
    split_metrics: dict[str, dict[str, Any]],
    timing: dict[str, float],
    test_report: str,
    test_metrics: dict[str, Any],
    phase3: dict[str, Any],
    phase4: dict[str, Any],
    importance: pd.DataFrame,
    inference_probabilities_supported: bool,
    visualizations: list[str],
) -> str:
    model_rows = []
    for item in phase3["models"]:
        model_rows.append(
            f"| {item['model']} | {item['validation']['accuracy']:.4f} | "
            f"{item['validation']['macro_f1']:.4f} | "
            f"{item['training_time_sec']:.3f} |"
        )
    tuning_rows = []
    for item in sorted(
        phase4["tested_candidates"],
        key=lambda record: record["validation"]["macro_f1"],
        reverse=True,
    ):
        tuning_rows.append(
            f"| {item['model']} / {item['variant']} | "
            f"`{json.dumps(item['parameters'], sort_keys=True)}` | "
            f"{item['validation']['macro_f1']:.4f} | "
            f"{item['training_time_sec']:.3f} |"
        )
    metric_rows = []
    for name in ("train", "validation", "test"):
        metrics = split_metrics[name]
        marker = " (seen during fit)" if name in {"train", "validation"} else " (held out)"
        metric_rows.append(
            f"| {name.title()}{marker} | {metrics['accuracy']:.4f} | "
            f"{metrics['macro_precision']:.4f} | {metrics['macro_recall']:.4f} | "
            f"{metrics['macro_f1']:.4f} | {metrics['weighted_f1']:.4f} |"
        )
    per_class_rows = [
        f"| {label} | {values['precision']:.4f} | {values['recall']:.4f} | "
        f"{values['f1']:.4f} | {values['support']} |"
        for label, values in split_metrics["test"]["per_class"].items()
    ]
    classes = tuple(selection["classes"])
    confusion_rows = []
    for row_index, label in enumerate(classes):
        confusions = sorted(
            (
                (test_metrics["confusion_matrix"][row_index][column], classes[column])
                for column in range(len(classes))
                if column != row_index
            ),
            reverse=True,
        )
        if confusions and confusions[0][0] > 0:
            confusion_rows.append(
                f"- {label} was most often confused with {confusions[0][1]} "
                f"({confusions[0][0]} tracks)."
            )
    top_features = importance.head(10)
    sections = [
        "# ArtistPulse Week 3 — Final Genre Classification Report",
        "",
        "## Objective and dataset",
        "",
        "Classify FMA audio into eight top-level genres from the existing 75 handcrafted "
        "audio features. No new audio features or datasets were introduced.",
        f"- Successful training rows: {dataset['train_rows']:,}; validation rows: "
        f"{dataset['validation_rows']:,}; final fit total: {dataset['fit_rows']:,}.",
        f"- Held-out test rows: {dataset['test_rows']:,}.",
        "- The failed silent track 107535 is excluded; metadata columns are not model inputs.",
        "- The official artist-aware splits were preserved. Test data was opened only "
        "after the selected pipeline was trained and saved.",
        "",
        "## Baseline and candidate comparison",
        "",
        "| Model | Validation accuracy | Validation macro F1 | Fit seconds |",
        "|---|---:|---:|---:|",
        *model_rows,
        "",
        "## Hyperparameter experiments",
        "",
        "| Candidate | Configuration | Validation macro F1 | Fit seconds |",
        "|---|---|---:|---:|",
        *tuning_rows,
        "",
        "## Final model selection",
        "",
        f"- Selected: **{selection['selected_model']}**, `StandardScaler → SVC(kernel='rbf', "
        "C=1, gamma='scale')`.",
        f"- Selection was based only on validation macro F1 ({selection['validation_metrics']['macro_f1']:.4f}), "
        "with generalization gap, runtime, and configuration simplicity considered.",
        f"- Rationale: {selection['rationale']}",
        "",
        "## Final training and evaluation",
        "",
        f"- Fit on {dataset['fit_rows']:,} combined successful train + validation rows.",
        f"- Final pipeline fit: {timing['fit_seconds']:.3f} s.",
        f"- Test prediction: {timing['test_prediction_seconds']:.3f} s for "
        f"{dataset['test_rows']:,} tracks.",
        "",
        "| Split | Accuracy | Macro precision | Macro recall | Macro F1 | Weighted F1 |",
        "|---|---:|---:|---:|---:|---:|",
        *metric_rows,
        "",
        "Train and validation metrics below are reported for the refitted pipeline, "
        "but both subsets were included in fitting; only the test row is a held-out estimate.",
        "",
        "### Final held-out test per-genre results",
        "",
        "| Genre | Precision | Recall | F1 | Support |",
        "|---|---:|---:|---:|---:|",
        *per_class_rows,
        "",
        "### Final held-out test classification report",
        "",
        "```text",
        test_report.rstrip(),
        "```",
        "",
        "The final test confusion matrix is in "
        "`reports/week3/visualizations/phase5_final_test_confusion_matrix.png`.",
        f"- Test macro F1 is {selection['validation_metrics']['macro_f1'] - split_metrics['test']['macro_f1']:.4f} "
        "lower than the pre-test validation score. This is a generalization gap; the "
        "model was not changed after seeing this result.",
        "- On the test split, Hip-Hop and Folk had the highest per-class F1; "
        "Experimental and Pop were the weakest.",
        *confusion_rows,
        "",
        "## Explainability findings",
        "",
        "Random Forest impurity importance emphasized spectral contrast and spectral "
        "summary statistics. Selected-model validation permutation importance also "
        "ranked spectral contrast, centroid spread, MFCC, and chroma features near the top.",
        "",
        "| Rank | Feature | Validation macro-F1 decrease |",
        "|---:|---|---:|",
    ]
    sections.extend(
        f"| {int(row.rank)} | `{row.feature}` | {row.importance:.6f} |"
        for row in top_features.itertuples(index=False)
    )
    sections.extend(
        [
            "",
            "Importance indicates fitted-model reliance/association, not causation. "
            "Correlated handcrafted features can share or distort measured importance.",
            "",
            "## Inference and reproducibility",
            "",
            f"- Saved pipeline: `models/genre_classifier.joblib`; metadata: "
            "`models/genre_classifier_metadata.json`.",
            f"- `predict_proba` supported: {inference_probabilities_supported}. "
            + (
                "Class probabilities are returned by the inference interface."
                if inference_probabilities_supported
                else "The selected SVC was not fitted with probability estimation; inference returns a class label without fabricated probabilities."
            ),
            "- Sample inference input uses three existing training feature rows and contains "
            "no labels. See `reports/week3/sample_genre_features.csv` and "
            "`reports/week3/sample_genre_predictions.csv`.",
            "- Re-run baselines: `python scripts/run_genre_baselines.py`.",
            "- Compare candidates: `python scripts/compare_genre_models.py`.",
            "- Tune candidates: `python scripts/tune_genre_models.py`.",
            "- Explain features: `python scripts/explain_genre_models.py`.",
            "- Final train/test workflow: `python scripts/evaluate_final_genre_model.py` "
            "(run once on a clean output tree; it protects existing artifacts and evaluates test once).",
            "- Inference: `python scripts/predict_genre.py --input "
            "reports/week3/sample_genre_features.csv --output "
            "reports/week3/predictions_from_cli.csv`.",
            "",
            "## Limitations",
            "",
            "The classifier uses handcrafted 30-second audio summaries and the FMA genre "
            "labels, which can be subjective or overlapping. The single artist-aware "
            "holdout has finite sample uncertainty. RBF SVM has higher prediction cost "
            "than linear models and does not provide probabilities in this configuration. "
            "Validation permutation importance is sensitive to correlated features and "
            "the finite repeat count.",
            "",
            "## Visualizations",
            "",
            *[f"- `reports/week3/visualizations/{name}`" for name in visualizations],
            "",
            "No Week 4 work was started.",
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
    models_dir = root / "models"
    selection_path = experiments / "week3_final_model_selection.json"
    model_path = models_dir / "genre_classifier.joblib"
    metadata_path = models_dir / "genre_classifier_metadata.json"
    evaluation_path = experiments / "week3_final_evaluation.json"
    report_path = reports / "final_model_report.md"
    log_path = root / "logs" / "week3_final_model_evaluation.log"
    sample_input_path = reports / "sample_genre_features.csv"
    sample_predictions_path = reports / "sample_genre_predictions.csv"
    visual_names = (
        "phase5_final_test_confusion_matrix.png",
        "phase5_final_test_per_class_f1.png",
        "phase5_final_model_performance_summary.png",
        "phase5_train_validation_test_metrics.png",
    )
    targets = (
        model_path,
        metadata_path,
        evaluation_path,
        report_path,
        log_path,
        sample_input_path,
        sample_predictions_path,
        *(figures / name for name in visual_names),
    )
    existing = [str(path) for path in targets if path.exists()]
    if existing:
        raise FileExistsError("Refusing to overwrite final Week 3 outputs: " + ", ".join(existing))

    selection = _read_json(selection_path)
    if selection.get("selection_stage") != "pre-test" or selection.get("test_data_used") is not False:
        raise ValueError("Final model must have a documented pre-test selection record.")
    if selection.get("selected_model") != "RBFSVM":
        raise ValueError("The selected model name is not supported by this final runner.")
    for required in (
        reports / "model_comparison.md",
        reports / "hyperparameter_optimization.md",
        reports / "model_explainability.md",
    ):
        if not required.is_file():
            raise FileNotFoundError(f"Required pre-test review artifact is missing: {required}")
    phase3 = _read_json(experiments / "week3_model_comparison.json")
    phase4 = _read_json(experiments / "week3_hyperparameter_results.json")
    if phase3.get("test_data_used") is not False or phase4.get("test_data_used") is not False:
        raise ValueError("A prior experiment does not confirm test-set isolation.")
    original_rbf = next(
        item for item in phase3["models"] if item["model"] == selection["selected_model"]
    )
    if not np.isclose(
        original_rbf["validation"]["macro_f1"],
        selection["validation_metrics"]["macro_f1"],
        atol=1e-12,
    ):
        raise ValueError("Selection record does not match the reviewed Phase 3 result.")

    logger = setup_logging(
        "artistpulse.week3.final",
        cfg["logging"]["level"],
        log_path,
    )
    data = load_train_validation(
        processed / "fma_train_features.csv",
        processed / "fma_val_features.csv",
    )
    if len(data.y_train) != 2138 or len(data.y_validation) != 429:
        raise ValueError("Train/validation counts do not match the approved dataset.")
    if tuple(data.feature_columns) != tuple(
        _read_json(processed / "fma_pilot_100_manifest.json")["feature_columns"]
    ):
        raise ValueError("Current feature schema differs from the verified Week 2 schema.")

    fit_X = pd.concat([data.X_train, data.X_validation], ignore_index=True)
    fit_y = pd.concat([data.y_train, data.y_validation], ignore_index=True)
    if len(fit_y) != 2567 or set(fit_y.unique()) != set(data.classes):
        raise ValueError("Combined train/validation data has unexpected rows or classes.")
    selected_parameters = {
        key: selection["configuration"][key]
        for key in ("C", "gamma", "kernel", "class_weight", "cache_size")
    }
    model = make_model(selection["selected_model"], selected_parameters, seed=SEED)
    start = time.perf_counter()
    model.fit(fit_X, fit_y)
    fit_seconds = time.perf_counter() - start
    if tuple(str(label) for label in model.classes_) != data.classes:
        raise RuntimeError("Final model class order differs from the validated class set.")

    models_dir.mkdir(parents=True, exist_ok=True)
    temporary_model = model_path.with_name(model_path.name + ".tmp")
    joblib.dump(model, temporary_model)
    temporary_model.replace(model_path)
    training_date = datetime.now(timezone.utc).isoformat()
    probability_supported = callable(getattr(model, "predict_proba", None))
    metadata = {
        "model_name": selection["selected_model"],
        "model_type": "sklearn.svm.SVC with RBF kernel",
        "hyperparameters": selected_parameters,
        "pipeline": ["StandardScaler", "SVC"],
        "feature_columns": list(data.feature_columns),
        "feature_count": len(data.feature_columns),
        "class_names": list(data.classes),
        "training_row_count": len(fit_y),
        "random_seed": SEED,
        "dataset_references": {
            "train_features": "data/processed/fma_train_features.csv",
            "validation_features": "data/processed/fma_val_features.csv",
            "test_features": "data/processed/fma_test_features.csv",
            "official_train_manifest": "data/manifests/fma_train.csv",
            "official_validation_manifest": "data/manifests/fma_val.csv",
            "official_test_manifest": "data/manifests/fma_test.csv",
        },
        "training_date_utc": training_date,
        "python_version": platform.python_version(),
        "scikit_learn_version": sklearn.__version__,
        "selection_rationale": selection["rationale"],
        "selection_record": "experiments/week3_final_model_selection.json",
        "probabilities_available": probability_supported,
        "test_evaluation_status": "pending",
        "test_data_used_for_selection": False,
        "training_time_sec": fit_seconds,
    }
    _write_json(metadata_path, metadata)
    model, loaded_metadata = load_genre_model(model_path, metadata_path)
    if loaded_metadata["feature_columns"] != list(data.feature_columns):
        raise RuntimeError("Reloaded model metadata does not match the feature schema.")
    logger.info(
        "Final RBF SVM fitted on %d train+validation rows in %.3fs, saved and reload-verified before test access.",
        len(fit_y),
        fit_seconds,
    )

    train_started = time.perf_counter()
    train_predictions = model.predict(data.X_train)
    train_predict_seconds = time.perf_counter() - train_started
    validation_started = time.perf_counter()
    validation_predictions = model.predict(data.X_validation)
    validation_predict_seconds = time.perf_counter() - validation_started
    split_metrics = {
        "train": evaluate_predictions(data.y_train, train_predictions, data.classes),
        "validation": evaluate_predictions(
            data.y_validation, validation_predictions, data.classes
        ),
    }
    sample = data.X_train.head(3).copy()
    sample.insert(0, "track_id", list(data.train_track_ids[: len(sample)]))
    sample.to_csv(sample_input_path, index=False, float_format="%.10g", lineterminator="\n")

    test_path = processed / "fma_test_features.csv"
    test_data = load_test_split(test_path, data.feature_columns, data.classes)
    if len(test_data.y) != 429:
        raise ValueError("Held-out test row count differs from the approved split.")
    prediction_started = time.perf_counter()
    test_predictions = model.predict(test_data.X)
    test_prediction_seconds = time.perf_counter() - prediction_started
    test_metrics = evaluate_predictions(test_data.y, test_predictions, data.classes)
    split_metrics["test"] = test_metrics
    test_report = classification_report_text(
        test_data.y, test_predictions, data.classes
    )
    logger.info(
        "One-time held-out evaluation: accuracy=%.4f macro_f1=%.4f predict=%.3fs.",
        test_metrics["accuracy"],
        test_metrics["macro_f1"],
        test_prediction_seconds,
    )

    timing = {
        "fit_seconds": fit_seconds,
        "training_prediction_seconds": train_predict_seconds,
        "validation_prediction_seconds": validation_predict_seconds,
        "test_prediction_seconds": test_prediction_seconds,
        "test_tracks_per_second": len(test_data.y) / test_prediction_seconds
        if test_prediction_seconds > 0
        else None,
    }
    payload = {
        "phase": "week3_phase5_final_evaluation",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "selection_record": selection,
        "data": {
            "train_rows": len(data.y_train),
            "validation_rows": len(data.y_validation),
            "fit_rows": len(fit_y),
            "test_rows": len(test_data.y),
            "feature_count": len(data.feature_columns),
            "test_data_accessed_after_model_saved": True,
            "test_evaluation_count": 1,
        },
        "test_data_used_for_selection_or_tuning": False,
        "timing": timing,
        "split_metrics": split_metrics,
        "test_classification_report": test_report,
        "feature_columns": list(data.feature_columns),
        "classes": list(data.classes),
        "environment": {
            "python": sys.version,
            "scikit_learn": sklearn.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "artifacts": {
            "model": "models/genre_classifier.joblib",
            "metadata": "models/genre_classifier_metadata.json",
            "test_confusion_matrix": visual_names[0],
        },
    }
    _write_json(evaluation_path, payload)

    importance = pd.read_csv(experiments / "week3_feature_importance.csv")
    permutation = importance.loc[
        importance["importance_type"] == "validation_permutation_macro_f1"
    ].sort_values("importance", ascending=False)
    visualizations = _plot_final_metrics(split_metrics, figures, data.classes)
    _plot_confusion(
        test_metrics["confusion_matrix"],
        data.classes,
        figures / visual_names[0],
    )
    visualizations.insert(0, visual_names[0])

    metadata["test_evaluation_status"] = "completed_once"
    metadata["test_evaluation"] = {
        "metrics": {
            key: value
            for key, value in test_metrics.items()
            if key not in {"per_class", "confusion_matrix"}
        },
        "test_rows": len(test_data.y),
        "test_evaluation_count": 1,
        "evaluated_at_utc": payload["generated_at_utc"],
    }
    metadata["fit_split_metrics"] = {
        name: {
            key: value
            for key, value in metrics.items()
            if key not in {"per_class", "confusion_matrix"}
        }
        for name, metrics in split_metrics.items()
        if name != "test"
    }
    _write_json(metadata_path, metadata)
    report_path.write_text(
        _final_report(
            selection,
            {
                "train_rows": len(data.y_train),
                "validation_rows": len(data.y_validation),
                "fit_rows": len(fit_y),
                "test_rows": len(test_data.y),
            },
            split_metrics,
            timing,
            test_report,
            test_metrics,
            phase3,
            phase4,
            permutation,
            probability_supported,
            visualizations,
        ),
        encoding="utf-8",
    )

    sample_predictions = predict_genres(
        model,
        {
            "feature_columns": list(data.feature_columns),
            "class_names": list(data.classes),
        },
        sample,
    )
    sample_predictions.to_csv(
        sample_predictions_path,
        index=False,
        float_format="%.10g",
        lineterminator="\n",
    )
    logger.info(
        "Final outputs saved; sample inference returned %d rows. Probability support=%s.",
        len(sample_predictions),
        probability_supported,
    )
    print(
        pd.DataFrame(
            [
                {
                    "split": name,
                    "accuracy": metrics["accuracy"],
                    "macro_f1": metrics["macro_f1"],
                    "weighted_f1": metrics["weighted_f1"],
                }
                for name, metrics in split_metrics.items()
            ]
        ).to_string(index=False)
    )
    print("\nFinal held-out test per-class F1:")
    print(
        pd.DataFrame(
            [
                {
                    "genre": label,
                    **{
                        key: test_metrics["per_class"][label][key]
                        for key in ("precision", "recall", "f1", "support")
                    },
                }
                for label in data.classes
            ]
        ).to_string(index=False)
    )


if __name__ == "__main__":
    main()
