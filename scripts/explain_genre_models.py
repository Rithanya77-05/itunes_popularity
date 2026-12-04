"""Compute Phase 4 model and validation-set feature explanations."""

from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from artistpulse.modeling.dataset import load_train_validation
from artistpulse.modeling.explainability import (
    logistic_regression_coefficients,
    random_forest_importance,
    validation_permutation_importance,
)
from artistpulse.modeling.pipelines import make_model
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

SEED = 42
SELECTION_PATH_PARTS = ("experiments", "week3_final_model_selection.json")


def _estimator(model: Any) -> Any:
    return model.named_steps["classifier"] if isinstance(model, Pipeline) else model


def _feature_family(feature: str) -> str:
    if feature.startswith("mfcc_"):
        return "MFCC"
    if feature.startswith("chroma_"):
        return "Chroma"
    if feature.startswith("spectral_"):
        return "Spectral"
    if feature.startswith("rms_"):
        return "RMS"
    if feature.startswith("zcr_"):
        return "ZCR"
    if feature == "tempo_bpm":
        return "Tempo"
    return "Other"


def _charts(
    output_dir: Path,
    forest: pd.DataFrame,
    coefficients: pd.DataFrame,
    permutation: pd.DataFrame,
    classes: tuple[str, ...],
) -> list[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    created = []

    top_forest = forest.head(20).sort_values("importance")
    figure, axis = plt.subplots(figsize=(9, 7))
    axis.barh(top_forest["feature"], top_forest["importance"], color="#4c78a8")
    axis.set_xlabel("Mean decrease in impurity")
    axis.set_title("Random Forest — top 20 impurity importances")
    figure.tight_layout()
    name = "phase4_random_forest_top20_importance.png"
    figure.savefig(output_dir / name, dpi=160)
    plt.close(figure)
    created.append(name)

    average_absolute = (
        coefficients.assign(abs_importance=coefficients["importance"].abs())
        .groupby("feature")["abs_importance"]
        .mean()
        .sort_values(ascending=False)
    )
    selected_features = average_absolute.head(15).index.tolist()
    heatmap = (
        coefficients.loc[coefficients["feature"].isin(selected_features)]
        .pivot(index="class_label", columns="feature", values="importance")
        .reindex(index=classes, columns=selected_features)
    )
    limit = float(np.abs(heatmap.to_numpy()).max())
    figure, axis = plt.subplots(figsize=(13, 6))
    image = axis.imshow(
        heatmap.to_numpy(),
        aspect="auto",
        cmap="coolwarm",
        vmin=-limit,
        vmax=limit,
    )
    axis.set_xticks(np.arange(len(selected_features)), selected_features, rotation=60, ha="right")
    axis.set_yticks(np.arange(len(classes)), classes)
    axis.set_title("Logistic Regression — signed coefficients on top 15 features")
    figure.colorbar(image, ax=axis, label="Coefficient (standardized feature units)")
    figure.tight_layout()
    name = "phase4_logistic_regression_coefficients.png"
    figure.savefig(output_dir / name, dpi=160)
    plt.close(figure)
    created.append(name)

    top_permutation = permutation.head(20).sort_values("importance")
    figure, axis = plt.subplots(figsize=(9, 7))
    axis.barh(
        top_permutation["feature"],
        top_permutation["importance"],
        xerr=top_permutation["importance_std"],
        color="#f58518",
        capsize=2,
    )
    axis.set_xlabel("Decrease in validation macro F1 after permutation")
    axis.set_title("Selected RBF SVM — validation permutation importance")
    figure.tight_layout()
    name = "phase4_selected_model_permutation_importance.png"
    figure.savefig(output_dir / name, dpi=160)
    plt.close(figure)
    created.append(name)
    return created


def _report(
    selection: dict[str, Any],
    forest: pd.DataFrame,
    coefficients: pd.DataFrame,
    permutation: pd.DataFrame,
    charts: list[str],
) -> str:
    top_families = (
        permutation.assign(family=permutation["feature"].map(_feature_family))
        .groupby("family")["importance"]
        .sum()
        .sort_values(ascending=False)
    )
    sections = [
        "# Week 3 Phase 4 — Model Explainability",
        "",
        f"- Selected candidate: **{selection['selected_model']}**, chosen before test access.",
        "- Random Forest impurity importance and Logistic Regression coefficients were "
        "computed using training data. Permutation importance used validation rows only.",
        "- No test data was opened.",
        "",
        "## Random Forest built-in feature importance",
        "",
        "| Rank | Feature | Mean decrease in impurity |",
        "|---:|---|---:|",
    ]
    sections.extend(
        f"| {int(row.rank)} | `{row.feature}` | {row.importance:.8f} |"
        for row in forest.head(20).itertuples(index=False)
    )
    sections.extend(
        [
            "",
            "Impurity importance measures how much a feature reduced node impurity "
            "across the fitted trees. It can favor features with many possible split "
            "points and does not provide a causal explanation.",
            "",
            "## Logistic Regression coefficients",
            "",
            "Coefficients are for standardized feature values. Positive coefficients "
            "push the linear decision toward the named genre; negative coefficients "
            "push away from it, conditional on the other features.",
            "",
        ]
    )
    for label in selection["classes"]:
        group = coefficients.loc[coefficients["class_label"] == label].copy()
        positive = group.nlargest(5, "importance")
        negative = group.nsmallest(5, "importance")
        sections.extend(
            [
                f"### {label}",
                "",
                "Strong positive: "
                + ", ".join(
                    f"`{row.feature}` ({row.importance:+.3f})"
                    for row in positive.itertuples(index=False)
                ),
                "Strong negative: "
                + ", ".join(
                    f"`{row.feature}` ({row.importance:+.3f})"
                    for row in negative.itertuples(index=False)
                ),
                "",
            ]
        )
    sections.extend(
        [
            "## Selected-model validation permutation importance",
            "",
            "Each feature was shuffled independently five times on a 75%-sized "
            "validation subsample. The score is the reduction in macro F1; a larger "
            "positive value means the fitted model relied more on that feature for "
            "these validation rows.",
            "",
            "| Rank | Feature | Mean macro-F1 decrease | Standard deviation |",
            "|---:|---|---:|---:|",
        ]
    )
    sections.extend(
        f"| {int(row.rank)} | `{row.feature}` | {row.importance:.6f} | "
        f"{row.importance_std:.6f} |"
        for row in permutation.head(20).itertuples(index=False)
    )
    sections.extend(
        [
            "",
            "### Feature-family summary",
            "",
            "| Family | Sum of mean permutation importances |",
            "|---|---:|",
        ]
    )
    sections.extend(f"| {family} | {value:.6f} |" for family, value in top_families.items())
    sections.extend(
        [
            "",
            "Family sums are descriptive only: correlated features can share, mask, "
            "or distort individual permutation importance. Shuffling can also create "
            "unrealistic feature combinations. Importance and coefficient association "
            "do not establish musical causation, and permutation scores can be "
            "negative from finite-sample variation.",
            "",
            "## Visualizations",
            "",
            *[f"- `reports/week3/visualizations/{name}`" for name in charts],
            "",
            "All explanations use the fixed 75-feature schema; no feature selection was performed.",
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
    selection_path = root.joinpath(*SELECTION_PATH_PARTS)
    output_csv = experiments / "week3_feature_importance.csv"
    report_path = reports / "model_explainability.md"
    log_path = root / "logs" / "week3_model_explainability.log"
    chart_names = (
        "phase4_random_forest_top20_importance.png",
        "phase4_logistic_regression_coefficients.png",
        "phase4_selected_model_permutation_importance.png",
    )
    targets = (output_csv, report_path, log_path, *(figures / name for name in chart_names))
    existing = [str(path) for path in targets if path.exists()]
    if existing:
        raise FileExistsError("Refusing to overwrite explainability outputs: " + ", ".join(existing))

    selection = json.loads(selection_path.read_text(encoding="utf-8"))
    if selection.get("test_data_used") is not False:
        raise ValueError("Selection record must be explicitly pre-test.")
    if selection.get("selected_model") != "RBFSVM":
        raise ValueError("Explainability runner currently expects selected RBFSVM.")
    logger = setup_logging(
        "artistpulse.week3.explainability",
        cfg["logging"]["level"],
        log_path,
    )
    data = load_train_validation(
        processed / "fma_train_features.csv",
        processed / "fma_val_features.csv",
    )

    forest = make_model("RandomForest", seed=SEED)
    start = time.perf_counter()
    forest.fit(data.X_train, data.y_train)
    logger.info("Fitted Random Forest for importance in %.2fs.", time.perf_counter() - start)
    forest_importance = random_forest_importance(forest, data.feature_columns)

    logistic = make_model("LogisticRegression", {"C": 1.0}, seed=SEED)
    start = time.perf_counter()
    logistic.fit(data.X_train, data.y_train)
    logger.info("Fitted Logistic Regression for coefficients in %.2fs.", time.perf_counter() - start)
    logistic_coefficients = logistic_regression_coefficients(
        logistic.named_steps["classifier"],
        data.feature_columns,
        data.classes,
    )

    selected = make_model(
        selection["selected_model"],
        {
            key: value
            for key, value in selection["configuration"].items()
            if key in {"C", "gamma", "kernel", "class_weight", "cache_size"}
        },
        seed=SEED,
    )
    start = time.perf_counter()
    selected.fit(data.X_train, data.y_train)
    logger.info("Fitted selected model for permutation analysis in %.2fs.", time.perf_counter() - start)
    permutation = validation_permutation_importance(
        selected,
        data.X_validation,
        data.y_validation,
        data.feature_columns,
        seed=SEED,
        repeats=5,
    )
    logger.info("Computed validation permutation importance with five repeats.")

    experiments.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    charts = _charts(figures, forest_importance, logistic_coefficients, permutation, data.classes)
    combined = pd.concat(
        [
            forest_importance,
            logistic_coefficients,
            permutation,
        ],
        ignore_index=True,
        sort=False,
    )
    if set(combined["feature"].dropna()) != set(data.feature_columns):
        raise RuntimeError("Feature importance output does not cover the expected features.")
    combined.to_csv(
        output_csv,
        index=False,
        float_format="%.10g",
        lineterminator="\n",
    )
    report_path.write_text(
        _report(selection, forest_importance, logistic_coefficients, permutation, charts),
        encoding="utf-8",
    )
    logger.info("Saved importance table, report, and %d charts.", len(charts))
    print("Random Forest top 10:")
    print(forest_importance.head(10).to_string(index=False))
    print("\nSelected RBF SVM validation permutation top 10:")
    print(permutation.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
