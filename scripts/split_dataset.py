"""
Week 2 Script: Artist-aware train / validation / test splitting.

Strategy:
  - Groups = artist_id (guarantees zero artist overlap between splits).
  - Labels = genre_top (used for stratification target).
  - Uses StratifiedGroupKFold(n_splits=7) → one fold ≈ 14.3%.
    * test  = 1 fold  (~14.3%)
    * val   = 1 fold  (~14.3%)
    * train = 5 folds (~71.4%)
  - Falls back to GroupShuffleSplit if StratifiedGroupKFold fails.
  - Verifies zero artist overlap programmatically.
  - Reports genre distribution per split.

Outputs:
  data/manifests/fma_train.csv
  data/manifests/fma_val.csv
  data/manifests/fma_test.csv
  reports/week2/split_analysis.md
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold, GroupShuffleSplit

from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed


def artist_aware_split(
    df: pd.DataFrame,
    seed: int = 42,
    test_frac: float = 1 / 7,
    val_frac: float = 1 / 7,
    logger: logging.Logger | None = None,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split df into train/val/test with zero artist overlap.

    Uses StratifiedGroupKFold(n_splits=7):
      fold-0 → test  (~14.3%)
      fold-1 → val   (~14.3%)
      folds 2-6 → train (~71.4%)

    Falls back to GroupShuffleSplit if stratification fails.
    """
    labels = df["genre_top"].values
    groups = df["artist_id"].fillna(-1).astype(int).values
    idx = np.arange(len(df))

    n_splits = 7  # gives ~14% per fold
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)

    try:
        folds = list(sgkf.split(idx, labels, groups))
        # fold 0: everything vs test
        trainval_idx, test_idx = folds[0]
        # fold 1 within trainval: val vs rest
        trainval_df = df.iloc[trainval_idx].reset_index(drop=True)
        tv_labels = trainval_df["genre_top"].values
        tv_groups = trainval_df["artist_id"].fillna(-1).astype(int).values
        tv_idx = np.arange(len(trainval_df))

        sgkf2 = StratifiedGroupKFold(n_splits=n_splits - 1, shuffle=True, random_state=seed)
        folds2 = list(sgkf2.split(tv_idx, tv_labels, tv_groups))
        train_rel_idx, val_rel_idx = folds2[0]

        train_df = trainval_df.iloc[train_rel_idx].reset_index(drop=True)
        val_df   = trainval_df.iloc[val_rel_idx].reset_index(drop=True)
        test_df  = df.iloc[test_idx].reset_index(drop=True)
        method = "StratifiedGroupKFold"
    except Exception as exc:
        if logger:
            logger.warning("StratifiedGroupKFold failed (%s); falling back to GroupShuffleSplit.", exc)
        gss = GroupShuffleSplit(n_splits=1, test_size=test_frac, random_state=seed)
        trainval_idx, test_idx = next(gss.split(idx, labels, groups))
        trainval_df = df.iloc[trainval_idx].reset_index(drop=True)
        tv_labels = trainval_df["genre_top"].values
        tv_groups = trainval_df["artist_id"].fillna(-1).astype(int).values
        tv_idx = np.arange(len(trainval_df))
        gss2 = GroupShuffleSplit(n_splits=1, test_size=val_frac / (1 - test_frac), random_state=seed)
        train_rel_idx, val_rel_idx = next(gss2.split(tv_idx, tv_labels, tv_groups))
        train_df = trainval_df.iloc[train_rel_idx].reset_index(drop=True)
        val_df   = trainval_df.iloc[val_rel_idx].reset_index(drop=True)
        test_df  = df.iloc[test_idx].reset_index(drop=True)
        method = "GroupShuffleSplit_fallback"

    return train_df, val_df, test_df, method


def verify_no_artist_overlap(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    logger: logging.Logger | None = None,
) -> dict:
    """Assert zero artist overlap. Raises AssertionError if violated."""
    train_artists = set(train_df["artist_id"].dropna().astype(int))
    val_artists   = set(val_df["artist_id"].dropna().astype(int))
    test_artists  = set(test_df["artist_id"].dropna().astype(int))

    tv_overlap  = train_artists & val_artists
    tt_overlap  = train_artists & test_artists
    vt_overlap  = val_artists  & test_artists

    result = {
        "train_val_artist_overlap": sorted(tv_overlap),
        "train_test_artist_overlap": sorted(tt_overlap),
        "val_test_artist_overlap": sorted(vt_overlap),
        "overlap_free": len(tv_overlap) == 0 and len(tt_overlap) == 0 and len(vt_overlap) == 0,
    }
    if logger:
        logger.info(
            "Artist overlap — train∩val: %d, train∩test: %d, val∩test: %d | overlap_free=%s",
            len(tv_overlap), len(tt_overlap), len(vt_overlap), result["overlap_free"],
        )
    return result


def genre_distribution(df: pd.DataFrame, split_name: str) -> dict:
    counts = df["genre_top"].value_counts().sort_index().to_dict()
    total = len(df)
    pcts = {g: round(100 * c / total, 1) for g, c in counts.items()}
    return {"split": split_name, "total": total, "counts": counts, "pct": pcts}


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    set_seed(cfg["project"]["seed"])
    logger = setup_logging(
        "artistpulse.split_dataset",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )

    manifests_dir = resolve_path(cfg, "manifests_dir")
    week2_reports_dir = resolve_path(cfg, "week2_reports_dir")
    week2_reports_dir.mkdir(parents=True, exist_ok=True)

    selection_csv = manifests_dir / "fma_selected_3000.csv"
    if not selection_csv.is_file():
        raise FileNotFoundError(
            f"Selection CSV not found: {selection_csv}. Run select_tracks.py first."
        )

    df = pd.read_csv(selection_csv)
    logger.info("Loaded %d selected tracks from %s", len(df), selection_csv)

    seed = int(cfg["project"]["seed"])
    train_df, val_df, test_df, method = artist_aware_split(df, seed=seed, logger=logger)

    # Verify overlap
    overlap_result = verify_no_artist_overlap(train_df, val_df, test_df, logger=logger)
    if not overlap_result["overlap_free"]:
        raise RuntimeError(
            f"Artist overlap detected! train∩val={overlap_result['train_val_artist_overlap'][:5]}, "
            f"train∩test={overlap_result['train_test_artist_overlap'][:5]}"
        )

    # Save CSVs
    train_csv = manifests_dir / "fma_train.csv"
    val_csv   = manifests_dir / "fma_val.csv"
    test_csv  = manifests_dir / "fma_test.csv"
    train_df.to_csv(train_csv, index=False)
    val_df.to_csv(val_csv,     index=False)
    test_df.to_csv(test_csv,   index=False)
    logger.info(
        "Saved splits — train: %d, val: %d, test: %d",
        len(train_df), len(val_df), len(test_df),
    )

    # Genre distribution per split
    dist_train = genre_distribution(train_df, "train")
    dist_val   = genre_distribution(val_df,   "val")
    dist_test  = genre_distribution(test_df,  "test")

    # --- Write split_analysis.md ---
    genres = sorted(df["genre_top"].unique())
    md_lines = [
        "# Artist-Aware Split Analysis",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        f"Splitting method: `{method}`",
        f"Random seed: `{seed}`",
        "",
        "## Split Sizes",
        "",
        f"| Split | Tracks | Artists | % of Total |",
        f"|:------|-------:|--------:|-----------:|",
        f"| Train | {len(train_df)} | {train_df['artist_id'].nunique()} | {100*len(train_df)/len(df):.1f}% |",
        f"| Val   | {len(val_df)} | {val_df['artist_id'].nunique()} | {100*len(val_df)/len(df):.1f}% |",
        f"| Test  | {len(test_df)} | {test_df['artist_id'].nunique()} | {100*len(test_df)/len(df):.1f}% |",
        f"| **Total** | **{len(df)}** | **{df['artist_id'].nunique()}** | 100.0% |",
        "",
        "## Artist Overlap Verification",
        "",
        f"- Train ∩ Val : **{len(overlap_result['train_val_artist_overlap'])} artists** ✅" if len(overlap_result['train_val_artist_overlap']) == 0 else f"- Train ∩ Val : ⚠️ {overlap_result['train_val_artist_overlap'][:5]}",
        f"- Train ∩ Test: **{len(overlap_result['train_test_artist_overlap'])} artists** ✅" if len(overlap_result['train_test_artist_overlap']) == 0 else f"- Train ∩ Test: ⚠️ {overlap_result['train_test_artist_overlap'][:5]}",
        f"- Val ∩ Test  : **{len(overlap_result['val_test_artist_overlap'])} artists** ✅" if len(overlap_result['val_test_artist_overlap']) == 0 else f"- Val ∩ Test: ⚠️ {overlap_result['val_test_artist_overlap'][:5]}",
        f"- **Overlap-free: {overlap_result['overlap_free']}**",
        "",
        "> **Why artist-aware splitting matters:** If the same artist appears in both",
        "> training and test sets, the model may learn artist-specific acoustic",
        "> signatures (voice timbre, production style) rather than genre patterns.",
        "> This would inflate test accuracy and produce a model that cannot",
        "> generalise to unseen artists.",
        "",
        "## Genre Distribution by Split",
        "",
        "| Genre | Total | Train | Val | Test |",
        "|:------|------:|------:|----:|-----:|",
    ]
    for genre in genres:
        total_g = df[df["genre_top"] == genre].shape[0]
        tr_g = train_df[train_df["genre_top"] == genre].shape[0]
        va_g = val_df[val_df["genre_top"] == genre].shape[0]
        te_g = test_df[test_df["genre_top"] == genre].shape[0]
        md_lines.append(f"| {genre} | {total_g} | {tr_g} | {va_g} | {te_g} |")

    md_lines += [
        "",
        "## Design Notes",
        "",
        "- Groups are defined by **artist_id**. Artists with `NaN` ID are treated as",
        "  their own group (group = -1).",
        "- `StratifiedGroupKFold(n_splits=7)` stratifies on `genre_top` while",
        "  keeping all tracks of one artist in the same fold.",
        "- Genre proportions may deviate slightly from 375/375/375 because artist",
        "  boundaries take priority over exact class balance.",
        "- **Never** use validation or test data for feature selection, threshold",
        "  tuning, or preprocessing decisions.",
    ]

    split_md_path = week2_reports_dir / "split_analysis.md"
    split_md_path.write_text("\n".join(md_lines), encoding="utf-8")
    logger.info("Saved split analysis report → %s", split_md_path)

    # Print summary
    print("\n=== Artist-Aware Split Summary ===")
    print(f"Method : {method}")
    print(f"Train  : {len(train_df):>5} tracks  |  {train_df['artist_id'].nunique()} artists")
    print(f"Val    : {len(val_df):>5} tracks  |  {val_df['artist_id'].nunique()} artists")
    print(f"Test   : {len(test_df):>5} tracks  |  {test_df['artist_id'].nunique()} artists")
    print(f"Artist overlap-free: {overlap_result['overlap_free']}")
    print(f"\nGenre distribution (Train | Val | Test):")
    for genre in genres:
        tr_g = train_df[train_df["genre_top"] == genre].shape[0]
        va_g = val_df[val_df["genre_top"] == genre].shape[0]
        te_g = test_df[test_df["genre_top"] == genre].shape[0]
        print(f"  {genre:<16}: {tr_g:>4} | {va_g:>4} | {te_g:>4}")


if __name__ == "__main__":
    main()
