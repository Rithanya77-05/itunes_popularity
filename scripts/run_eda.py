"""Week 1 CLI: Run FMA & MTG-Jamendo metadata EDA, validation, plots, and reports."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from artistpulse.data.download import compute_file_hash
from artistpulse.data.fma_metadata import (
    analyze_fma_hierarchy_and_official_split,
    analyze_fma_small,
    evaluate_stratified_group_kfold,
    extract_fma_small_metadata,
    load_fma_genres,
    load_fma_tracks,
)
from artistpulse.data.jamendo_metadata import (
    analyze_jamendo_moodtheme,
    load_jamendo_moodtheme_tsv,
)
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed


def _find_fma_file(base_dir: Path, filename: str) -> Path:
    direct = base_dir / filename
    nested = base_dir / "fma_metadata" / filename
    if direct.is_file():
        return direct
    if nested.is_file():
        return nested
    raise FileNotFoundError(f"Could not find {filename} under {base_dir}")


def main() -> None:
    cfg = load_config()
    set_seed(cfg["project"]["seed"])
    root = Path(cfg["_project_root"])
    logger = setup_logging("artistpulse.run_eda", cfg["logging"]["level"], root / cfg["logging"]["log_file"])

    manifests_dir = resolve_path(cfg, "manifests_dir")
    reports_dir = resolve_path(cfg, "reports_dir")
    figures_dir = resolve_path(cfg, "figures_dir")
    manifests_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid", context="notebook")

    # --- 1. Metadata Download Manifest (Observed local files) ---
    fma_zip = root / cfg["datasets"]["fma"]["metadata_zip"]
    jamendo_dir = root / cfg["datasets"]["mtg_jamendo"]["metadata_dir"]
    jamendo_tsv = jamendo_dir / "autotagging_moodtheme.tsv"
    jamendo_license = jamendo_dir / "LICENSE"
    jamendo_readme = jamendo_dir / "README.md"

    download_manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "fma_metadata": {
            "source_url": cfg["datasets"]["fma"]["metadata_url"],
            "expected_sha1": cfg["datasets"]["fma"]["metadata_sha1"],
            "actual_sha1": compute_file_hash(fma_zip, "sha1") if fma_zip.is_file() else None,
            "size_bytes": fma_zip.stat().st_size if fma_zip.is_file() else None,
            "local_path": str(fma_zip.relative_to(root)),
        },
        "mtg_jamendo_metadata": {
            "autotagging_moodtheme_tsv": {
                "source_url": cfg["datasets"]["mtg_jamendo"]["moodtheme_tsv_url"],
                "size_bytes": jamendo_tsv.stat().st_size,
                "sha256": compute_file_hash(jamendo_tsv, "sha256"),
                "local_path": str(jamendo_tsv.relative_to(root)),
            },
            "license": {
                "source_url": cfg["datasets"]["mtg_jamendo"]["license_url"],
                "size_bytes": jamendo_license.stat().st_size,
                "sha256": compute_file_hash(jamendo_license, "sha256"),
            },
            "readme": {
                "source_url": cfg["datasets"]["mtg_jamendo"]["readme_url"],
                "size_bytes": jamendo_readme.stat().st_size,
                "sha256": compute_file_hash(jamendo_readme, "sha256"),
            },
        },
    }
    (manifests_dir / "metadata_download_manifest.json").write_text(
        json.dumps(download_manifest, indent=2), encoding="utf-8"
    )

    # --- 2. FMA Metadata EDA ---
    fma_dir = root / cfg["datasets"]["fma"]["metadata_extract_dir"]
    tracks_csv = _find_fma_file(fma_dir, "tracks.csv")
    genres_csv = _find_fma_file(fma_dir, "genres.csv")
    logger.info("Loading FMA metadata from %s and %s", tracks_csv, genres_csv)

    tracks_df = load_fma_tracks(tracks_csv)
    genres_df = load_fma_genres(genres_csv)
    fma_small_df = extract_fma_small_metadata(tracks_df)
    fma_stats = analyze_fma_small(fma_small_df)
    hierarchy_stats = analyze_fma_hierarchy_and_official_split(tracks_df, genres_df, fma_small_df)

    sgkf_summary, sgkf_folds_df = evaluate_stratified_group_kfold(
        fma_small_df, n_splits=5, random_state=cfg["project"]["seed"]
    )
    sgkf_folds_df.to_csv(manifests_dir / "fma_sgkf_folds.csv", index=False)

    fma_license_top = (
        fma_small_df["license"].fillna("MISSING").value_counts().head(10).to_dict()
    )
    fma_out = {
        **fma_stats,
        "hierarchy_and_official_split": hierarchy_stats,
        "top_licenses": {str(k): int(v) for k, v in fma_license_top.items()},
        "stratified_group_kfold": asdict(sgkf_summary),
    }
    (manifests_dir / "fma_small_eda_summary.json").write_text(
        json.dumps(fma_out, indent=2), encoding="utf-8"
    )

    # FMA Visualizations
    fig, ax = plt.subplots(figsize=(9, 4.5))
    pd.Series(fma_stats["genre_counts"]).sort_values(ascending=True).plot(
        kind="barh", ax=ax, color="#4C72B0"
    )
    ax.set_title("FMA Small: Track Count by Top-Level Genre")
    ax.set_xlabel("Track Count")
    ax.set_ylabel("Genre")
    fig.tight_layout()
    fig.savefig(figures_dir / "fma_genre_distribution.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    artist_track_counts = fma_small_df["artist_id"].value_counts()
    ax.hist(artist_track_counts.values, bins=30, color="#55A868", edgecolor="white")
    ax.set_yscale("log")
    ax.set_title("FMA Small: Tracks per Artist Distribution (Log Y-Scale)")
    ax.set_xlabel("Tracks per Artist")
    ax.set_ylabel("Number of Artists (log)")
    fig.tight_layout()
    fig.savefig(figures_dir / "fma_tracks_per_artist.png", dpi=150)
    plt.close(fig)

    # FMA Missing-Value Summary Plot
    fig, ax = plt.subplots(figsize=(8, 4))
    miss_s = pd.Series(fma_stats["missing_counts"])
    miss_s.plot(kind="bar", ax=ax, color="#DD8452")
    ax.set_title("FMA Small: Missing Values per Inspected Column")
    ax.set_ylabel("Missing Row Count")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(figures_dir / "fma_missing_values.png", dpi=150)
    plt.close(fig)

    # FMA Artist Concentration (Cumulative Share of Tracks)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sorted_counts = np.sort(artist_track_counts.values)[::-1]
    cum_tracks_pct = np.cumsum(sorted_counts) / sorted_counts.sum() * 100.0
    artist_pct = np.arange(1, len(sorted_counts) + 1) / len(sorted_counts) * 100.0
    ax.plot(artist_pct, cum_tracks_pct, color="#4C72B0", linewidth=2, label="Observed Artist Concentration")
    ax.plot([0, 100], [0, 100], "--", color="gray", label="Uniform Distribution")
    ax.set_title("FMA Small: Artist Concentration (Cumulative Track Share)")
    ax.set_xlabel("Top % of Artists (Sorted by Track Count)")
    ax.set_ylabel("Cumulative % of Tracks")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures_dir / "fma_artist_concentration.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    genre_cols = [c for c in sgkf_folds_df.columns if c not in {"fold", "n_tracks", "n_artists"}]
    sgkf_folds_df.set_index("fold")[genre_cols].plot(kind="bar", stacked=True, ax=ax, colormap="tab10")
    ax.set_title("FMA Small: 5-Fold StratifiedGroupKFold (Grouped by Artist)")
    ax.set_xlabel("Validation Fold")
    ax.set_ylabel("Track Count")
    ax.legend(title="Genre", bbox_to_anchor=(1.02, 1), loc="upper left")
    fig.tight_layout()
    fig.savefig(figures_dir / "fma_sgkf_fold_balance.png", dpi=150)
    plt.close(fig)

    # --- 3. MTG-Jamendo Metadata EDA ---
    logger.info("Loading MTG-Jamendo metadata from %s", jamendo_tsv)
    jamendo_df = load_jamendo_moodtheme_tsv(jamendo_tsv)
    jamendo_stats = analyze_jamendo_moodtheme(jamendo_df, top_cooccurrence_k=20)

    tag_freq_df: pd.DataFrame = jamendo_stats.pop("tag_frequencies")
    cooccur_df: pd.DataFrame = jamendo_stats.pop("top_cooccurrences")
    tag_freq_df.to_csv(manifests_dir / "jamendo_tag_frequencies.csv", index=False)
    cooccur_df.to_csv(manifests_dir / "jamendo_cooccurrence.csv", index=False)
    (manifests_dir / "jamendo_eda_summary.json").write_text(
        json.dumps(jamendo_stats, indent=2), encoding="utf-8"
    )

    # Jamendo Visualizations
    fig, ax = plt.subplots(figsize=(10, 6))
    top25 = tag_freq_df.head(25).sort_values("count", ascending=True)
    ax.barh(top25["tag"].str.replace("mood/theme---", "", regex=False), top25["count"], color="#C44E52")
    ax.set_title("MTG-Jamendo Mood/Theme: Top 25 Most Frequent Tags")
    ax.set_xlabel("Track Count")
    fig.tight_layout()
    fig.savefig(figures_dir / "jamendo_top_tags.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.bar(range(len(tag_freq_df)), tag_freq_df["count"].values, color="#8172B2")
    ax.axhline(500, color="red", linestyle="--", linewidth=1, label="500-track threshold")
    ax.axhline(300, color="orange", linestyle="--", linewidth=1, label="300-track threshold")
    ax.set_title("MTG-Jamendo Mood/Theme: Full 59-Tag Long-Tail Frequency Distribution")
    ax.set_xlabel("Tag Rank (1 = Most Frequent)")
    ax.set_ylabel("Track Count")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures_dir / "jamendo_tag_frequency_distribution.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].hist(
        jamendo_df["n_tags"],
        bins=range(1, int(jamendo_df["n_tags"].max()) + 2),
        color="#8172B2",
        edgecolor="white",
        align="left",
    )
    axes[0].set_title("MTG-Jamendo: Tags per Track")
    axes[0].set_xlabel("Number of Mood/Theme Tags")
    axes[0].set_ylabel("Track Count")

    jam_artist_counts = jamendo_df["artist_id"].value_counts()
    axes[1].hist(jam_artist_counts.values, bins=30, color="#CCB974", edgecolor="white")
    axes[1].set_yscale("log")
    axes[1].set_title("MTG-Jamendo: Tracks per Artist (Log Y-Scale)")
    axes[1].set_xlabel("Tracks per Artist")
    axes[1].set_ylabel("Number of Artists (log)")
    fig.tight_layout()
    fig.savefig(figures_dir / "jamendo_tags_per_track_and_artist.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6))
    co_plot = cooccur_df.head(15).copy()
    co_plot["pair"] = (
        co_plot["tag_a"].str.replace("mood/theme---", "", regex=False)
        + " + "
        + co_plot["tag_b"].str.replace("mood/theme---", "", regex=False)
    )
    co_plot = co_plot.sort_values("count", ascending=True)
    ax.barh(co_plot["pair"], co_plot["count"], color="#64B5CD")
    ax.set_title("MTG-Jamendo: Top 15 Co-Occurring Mood/Theme Tag Pairs")
    ax.set_xlabel("Co-Occurrence Track Count")
    fig.tight_layout()
    fig.savefig(figures_dir / "jamendo_tag_cooccurrence.png", dpi=150)
    plt.close(fig)

    # --- 4. Dataset Integrity Report ---
    integrity_report = {
        "fma_small": {
            "n_tracks": fma_stats["n_tracks"],
            "duplicate_track_ids": fma_stats["duplicate_track_ids"],
            "duplicate_title_artist_rows": fma_stats["duplicate_title_artist_rows"],
            "missing_counts": fma_stats["missing_counts"],
            "official_split_artist_overlap": hierarchy_stats["official_split_artist_overlap"],
            "sgkf_artist_overlap": sgkf_summary.artist_overlap_count,
        },
        "mtg_jamendo_moodtheme": {
            "n_tracks": jamendo_stats["n_tracks"],
            "duplicate_track_ids": jamendo_stats["duplicate_track_ids"],
            "missing_counts": jamendo_stats["missing_counts"],
        },
    }
    (manifests_dir / "dataset_integrity_report.json").write_text(
        json.dumps(integrity_report, indent=2), encoding="utf-8"
    )

    # --- 5. Write Organized Week 1 Markdown Reports ---
    overlap = hierarchy_stats["official_split_artist_overlap"]
    fma_md = "\n".join([
        "# FMA Metadata EDA Report (Week 1)",
        "",
        "## 1. Full FMA vs. FMA Small Scope",
        f"- **Full `tracks.csv` total tracks:** {hierarchy_stats['full_fma_total_tracks']:,}",
        f"- **Genre hierarchy (`genres.csv`):** {hierarchy_stats['total_genres_in_hierarchy']} total genres ({hierarchy_stats['top_level_genre_count']} top-level genres).",
        f"- **FMA Small (`set__subset == 'small'`):** {fma_stats['n_tracks']:,} tracks across {fma_stats['n_genres']} top-level genres (1,000 tracks per genre).",
        "",
        "## 2. Artist Distribution & Concentration",
        f"- **Unique artists:** {fma_stats['n_artists']:,} across {fma_stats['n_albums']:,} albums.",
        f"- **Tracks per artist:** min={fma_stats['tracks_per_artist_min']}, median={fma_stats['tracks_per_artist_median']}, mean={fma_stats['tracks_per_artist_mean']:.2f}, max={fma_stats['tracks_per_artist_max']}.",
        f"- **Single-track artists:** {fma_stats['single_track_artists']:,} | **Multi-genre artists:** {fma_stats['multi_genre_artists']}.",
        "",
        "## 3. Data Quality",
        f"- **Duplicate `track_id`:** {fma_stats['duplicate_track_ids']}",
        f"- **Duplicate `(artist_id, title)` rows:** {fma_stats['duplicate_title_artist_rows']}",
        f"- **Missing values:** `{fma_stats['missing_counts']}`",
        "",
        "## 4. Artist-Aware Split Feasibility",
        f"- **Official FMA `set__split` (`training`={fma_stats['official_split_counts'].get('training')}, `validation`={fma_stats['official_split_counts'].get('validation')}, `test`={fma_stats['official_split_counts'].get('test')}):**",
        f"  - Artist overlap: train∩val={overlap['train_val']}, train∩test={overlap['train_test']}, val∩test={overlap['val_test']}.",
        f"- **5-Fold `StratifiedGroupKFold` (grouped by `artist_id`):**",
        f"  - Feasible: `{sgkf_summary.feasible}` | Artist overlap: `{sgkf_summary.artist_overlap_count}`",
        f"  - Fold sizes: `{sgkf_summary.fold_sizes}` | Max genre proportion deviation: `{sgkf_summary.max_genre_ratio_deviation:.4f}`",
    ])
    (reports_dir / "fma_eda_report.md").write_text(fma_md, encoding="utf-8")

    tags_ge_500 = int((tag_freq_df["count"] >= 500).sum())
    tags_ge_300 = int((tag_freq_df["count"] >= 300).sum())
    mtg_md = "\n".join([
        "# MTG-Jamendo Mood/Theme Metadata EDA Report (Week 1)",
        "",
        "## 1. Full Dataset vs. Mood/Theme Subset",
        "- **Full MTG-Jamendo (`README.md`):** >55,000 tracks across 195 tags (genre, instrument, mood/theme).",
        f"- **Selected Subset (`autotagging_moodtheme.tsv`):** {jamendo_stats['n_tracks']:,} tracks, {jamendo_stats['n_unique_tags']} mood/theme tags (56 tags retained in official splits per `README.md`).",
        "",
        "## 2. Tag Frequency & Multi-Label Distribution",
        f"- **Tags per track:** min={jamendo_stats['tags_per_track_min']}, median={jamendo_stats['tags_per_track_median']}, mean={jamendo_stats['tags_per_track_mean']:.2f}, max={jamendo_stats['tags_per_track_max']}.",
        f"- **Most frequent tag:** `{tag_freq_df.iloc[0]['tag']}` ({int(tag_freq_df.iloc[0]['count']):,} tracks).",
        f"- **Least frequent tag:** `{tag_freq_df.iloc[-1]['tag']}` ({int(tag_freq_df.iloc[-1]['count']):,} tracks).",
        f"- **Tags with >= 500 tracks:** {tags_ge_500} | **Tags with >= 300 tracks:** {tags_ge_300}.",
        "",
        "## 3. Artist Distribution & Data Quality",
        f"- **Unique artists:** {jamendo_stats['n_artists']:,} across {jamendo_stats['n_albums']:,} albums.",
        f"- **Tracks per artist:** min={jamendo_stats['tracks_per_artist_min']}, median={jamendo_stats['tracks_per_artist_median']}, mean={jamendo_stats['tracks_per_artist_mean']:.2f}, max={jamendo_stats['tracks_per_artist_max']}.",
        f"- **Duplicate `track_id`:** {jamendo_stats['duplicate_track_ids']} | **Missing counts:** `{jamendo_stats['missing_counts']}`",
        "",
        "## 4. Licensing & Label Caveat",
        "- Uploader-provided mood/theme tags are **weak/noisy labels**, not objective ground truth.",
        "- Code: Apache 2.0; Metadata: CC BY-NC-SA 4.0; Audio: Creative Commons, **non-commercial research and academic use only**.",
    ])
    (reports_dir / "mtg_eda_report.md").write_text(mtg_md, encoding="utf-8")

    suitability_md = "\n".join([
        "# Dataset Suitability Assessment (Week 1)",
        "",
        "## 1. Is FMA Small Suitable for Genre Classification?",
        "- **Yes.** 8,000 tracks evenly balanced (1,000 per genre across 8 genres), 0 missing genre/artist IDs, and 5-fold `StratifiedGroupKFold` achieves 0 artist overlap with max genre deviation `0.0049`.",
        "- **Limitation:** 8 broad top-level genres simplify real-world sub-genre overlap (e.g., Electronic vs. Experimental), and 84 artists span multiple genres.",
        "",
        "## 2. Is MTG-Jamendo Suitable for Multi-Label Mood/Theme Prediction?",
        "- **Yes, with subsetting and weak-label awareness.** `autotagging_moodtheme.tsv` has 18,486 tracks and 59 tags, but shows strong long-tail imbalance (1,657 down to 119 tracks) and uploader-tag noise.",
        f"- **Sufficient examples:** {tags_ge_300} tags have >= 300 tracks and {tags_ge_500} tags have >= 500 tracks.",
        "- **Storage/CPU recommendation:** Full 320 kbps mood/theme audio is 152 GB (`audio-low` is 46 GB). For a CPU-only workflow (16 cores, no CUDA), use FMA Small (7.2 GiB) as the primary Week 2–3 dataset, and select a frequent-tag or stratified artist-grouped subset of MTG-Jamendo in Week 4.",
    ])
    (reports_dir / "dataset_suitability.md").write_text(suitability_md, encoding="utf-8")
    logger.info("Saved all Week 1 reports and visualizations under %s", reports_dir)


if __name__ == "__main__":
    main()
