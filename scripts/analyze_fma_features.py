"""
Week 2 Script: Generate audio visualizations and EDA reports.

Requires the feature dataset to exist (run extract_fma_features.py first).

Visualizations saved to reports/week2/visualizations/:
  1. example_waveform.png
  2. example_spectrogram.png
  3. example_mel_spectrogram.png
  4. example_mfcc_heatmap.png
  5. example_chroma.png
  6. spectral_centroid_mean_by_genre.png
  7. rms_mean_by_genre.png
  8. zcr_mean_by_genre.png
  9. feature_correlation_heatmap.png
  10. selected_features_by_genre_boxplot.png

Reports saved to reports/week2/:
  audio_preprocessing_report.md
  feature_extraction_report.md
  performance_report.md
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import librosa
import librosa.display
import numpy as np
import pandas as pd
import seaborn as sns

from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed
from artistpulse.utils.ffmpeg import configure_ffmpeg
from artistpulse.preprocessing.audio_loader import load_audio
from artistpulse.preprocessing.audio_cleaner import normalize_waveform


def _resolve_audio_dir(root: Path) -> Path:
    new_layout = root / "data" / "raw" / "fma_small"
    if new_layout.is_dir() and any(new_layout.iterdir()):
        return new_layout
    from artistpulse.data.audio_verify import resolve_fma_audio_root
    return resolve_fma_audio_root(root / "data" / "raw" / "fma" / "fma_small")


def track_path(audio_dir: Path, track_id: int) -> Path:
    tid_str = f"{int(track_id):06d}"
    return audio_dir / tid_str[:3] / f"{tid_str}.mp3"


def main() -> None:
    cfg = load_config()
    set_seed(cfg["project"]["seed"])
    root = Path(cfg["_project_root"])
    logger = setup_logging(
        "artistpulse.analyze_fma_features",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )
    configure_ffmpeg()

    figures_dir = resolve_path(cfg, "week2_figures_dir")
    reports_dir = resolve_path(cfg, "week2_reports_dir")
    figures_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    manifests_dir = resolve_path(cfg, "manifests_dir")

    features_path = root / cfg["features"]["output_parquet"]
    if not features_path.is_file():
        raise FileNotFoundError(f"Feature dataset not found: {features_path}. Run extract_fma_features.py first.")

    df = pd.read_parquet(features_path)
    success_df = df[df["extraction_status"] == "success"].copy().reset_index(drop=True)
    logger.info("Loaded features: %d successful tracks", len(success_df))

    feature_cols = [
        c for c in success_df.columns
        if c not in {"track_id", "genre_top", "extraction_status", "error_message"}
    ]
    feat_matrix = success_df[feature_cols].astype(float)
    sns.set_theme(style="whitegrid", context="notebook")

    # --- Audio example (one track per genre, pick genre with most valid tracks) ---
    audio_dir = _resolve_audio_dir(root)
    # Use alphabetically first genre, first track that has the audio file
    example_row = None
    example_path = None
    for genre in sorted(success_df["genre_top"].unique()):
        genre_tracks = success_df[success_df["genre_top"] == genre]
        for _, row in genre_tracks.head(10).iterrows():
            p = track_path(audio_dir, int(row["track_id"]))
            if p.is_file() and p.stat().st_size > 0:
                example_row = row
                example_path = p
                break
        if example_path is not None:
            break

    if example_path is not None:
        logger.info("Using example track %d (%s) from %s",
                    int(example_row["track_id"]), example_row["genre_top"], example_path)
        loaded = load_audio(example_path, target_sr=22050, mono=True)
        y = normalize_waveform(loaded.waveform, mode="peak")
        sr = loaded.sample_rate
        n_fft = int(cfg["features"]["n_fft"])
        hop_length = int(cfg["features"]["hop_length"])
        n_mfcc = int(cfg["features"]["n_mfcc"])

        # 1a. Waveform
        fig, ax = plt.subplots(figsize=(10, 3))
        librosa.display.waveshow(y, sr=sr, ax=ax)
        ax.set_title(f"Waveform — Track {int(example_row['track_id'])} ({example_row['genre_top']})")
        ax.set_xlabel("Time (s)"); ax.set_ylabel("Amplitude")
        fig.tight_layout()
        fig.savefig(figures_dir / "example_waveform.png", dpi=150); plt.close(fig)

        # 1b. STFT Spectrogram
        D = librosa.amplitude_to_db(
            np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop_length)), ref=np.max
        )
        fig, ax = plt.subplots(figsize=(10, 4))
        img = librosa.display.specshow(D, sr=sr, hop_length=hop_length,
                                       x_axis="time", y_axis="hz", ax=ax)
        ax.set_title(f"Spectrogram — Track {int(example_row['track_id'])}")
        fig.colorbar(img, ax=ax, format="%+2.0f dB"); fig.tight_layout()
        fig.savefig(figures_dir / "example_spectrogram.png", dpi=150); plt.close(fig)

        # 1c. Mel spectrogram
        mel = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=n_fft, hop_length=hop_length)
        mel_db = librosa.power_to_db(mel, ref=np.max)
        fig, ax = plt.subplots(figsize=(10, 4))
        img = librosa.display.specshow(mel_db, sr=sr, hop_length=hop_length,
                                       x_axis="time", y_axis="mel", ax=ax)
        ax.set_title(f"Mel Spectrogram — Track {int(example_row['track_id'])}")
        fig.colorbar(img, ax=ax, format="%+2.0f dB"); fig.tight_layout()
        fig.savefig(figures_dir / "example_mel_spectrogram.png", dpi=150); plt.close(fig)

        # 1d. MFCC heatmap
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc,
                                     n_fft=n_fft, hop_length=hop_length)
        fig, ax = plt.subplots(figsize=(10, 4))
        img = librosa.display.specshow(mfcc, sr=sr, hop_length=hop_length,
                                       x_axis="time", ax=ax)
        ax.set_title(f"MFCC — Track {int(example_row['track_id'])}")
        ax.set_ylabel("MFCC Coefficient")
        fig.colorbar(img, ax=ax); fig.tight_layout()
        fig.savefig(figures_dir / "example_mfcc_heatmap.png", dpi=150); plt.close(fig)

        # 1e. Chroma
        chroma = librosa.feature.chroma_stft(y=y, sr=sr, n_fft=n_fft, hop_length=hop_length)
        fig, ax = plt.subplots(figsize=(10, 4))
        img = librosa.display.specshow(chroma, sr=sr, hop_length=hop_length,
                                       x_axis="time", y_axis="chroma", ax=ax)
        ax.set_title(f"Chroma — Track {int(example_row['track_id'])}")
        fig.colorbar(img, ax=ax); fig.tight_layout()
        fig.savefig(figures_dir / "example_chroma.png", dpi=150); plt.close(fig)

        logger.info("Saved 5 example audio visualizations.")
    else:
        logger.warning("No audio files found under %s — skipping waveform visualizations.", audio_dir)

    # --- 2. Feature distribution plots (3 features × 1 plot each) ---
    for feat_name, label in [
        ("spectral_centroid_mean", "Spectral Centroid Mean (Hz)"),
        ("rms_mean", "RMS Energy Mean"),
        ("zcr_mean", "Zero-Crossing Rate Mean"),
    ]:
        if feat_name not in feat_matrix.columns:
            continue
        fig, ax = plt.subplots(figsize=(9, 4))
        for genre in sorted(success_df["genre_top"].unique()):
            vals = feat_matrix.loc[success_df["genre_top"] == genre, feat_name]
            ax.hist(vals.dropna(), bins=30, alpha=0.5, label=genre)
        ax.set_title(f"Distribution of {label} by Genre")
        ax.set_xlabel(label); ax.set_ylabel("Count")
        ax.legend(fontsize=7, ncol=2); fig.tight_layout()
        fname = feat_name.replace(" ", "_") + "_by_genre.png"
        fig.savefig(figures_dir / fname, dpi=150); plt.close(fig)
    logger.info("Saved feature distribution plots.")

    # --- 3. Feature correlation heatmap ---
    fig, ax = plt.subplots(figsize=(14, 12))
    corr = feat_matrix.corr()
    sns.heatmap(corr, ax=ax, cmap="coolwarm", center=0,
                xticklabels=False, yticklabels=False)
    ax.set_title(f"Feature Correlation Heatmap ({len(feature_cols)} features)")
    fig.tight_layout()
    fig.savefig(figures_dir / "feature_correlation_heatmap.png", dpi=150); plt.close(fig)
    logger.info("Saved correlation heatmap.")

    # --- 4. Genre boxplots for 4 key features ---
    selected_feats = ["mfcc_1_mean", "spectral_centroid_mean", "tempo_bpm", "rms_mean"]
    available = [f for f in selected_feats if f in feat_matrix.columns]
    if available:
        fig, axes = plt.subplots(1, len(available), figsize=(5 * len(available), 5))
        if len(available) == 1:
            axes = [axes]
        for ax, feat in zip(axes, available):
            plot_df = success_df[["genre_top"]].copy()
            plot_df[feat] = feat_matrix[feat].values
            plot_df.boxplot(column=feat, by="genre_top", ax=ax, rot=45)
            ax.set_title(feat); ax.set_xlabel("")
        fig.suptitle("Selected Features by Genre", y=1.02, fontsize=14)
        fig.tight_layout()
        fig.savefig(figures_dir / "selected_features_by_genre_boxplot.png", dpi=150)
        plt.close(fig)
        logger.info("Saved genre boxplots.")

    # --- 5. Markdown reports ---
    int_summary = {}
    int_sum_path = manifests_dir / "fma_integrity_summary.json"
    if int_sum_path.is_file():
        int_summary = json.loads(int_sum_path.read_text())

    feat_manifest = {}
    feat_man_path = manifests_dir / "fma_feature_manifest.json"
    if feat_man_path.is_file():
        feat_manifest = json.loads(feat_man_path.read_text())

    sel_summary = {}
    sel_sum_path = manifests_dir / "fma_selection_summary.json"
    if sel_sum_path.is_file():
        sel_summary = json.loads(sel_sum_path.read_text())

    # --- Preprocessing report ---
    preproc_md = "\n".join([
        "# Audio Preprocessing Report — Week 2",
        "",
        "## Pipeline",
        "1. **Load** — `librosa.load()` with FFmpeg backend → 22,050 Hz mono float32.",
        "2. **Validate** — check NaN/Inf, minimum duration ≥1 s, non-silence.",
        "3. **Duration policy** — cap at 30 s (truncate tail); reject if < 1 s.",
        "4. **Normalize** — peak normalization: divide by max|amplitude| → [-1, +1].",
        "5. **Segment** — whole-track mode: single 30-second window for all features.",
        "",
        "## Audio Integrity",
        f"- Total tracks checked  : {int_summary.get('total_tracks', 'N/A')}",
        f"- Valid (decodable)     : {int_summary.get('valid', 'N/A')}",
        f"- Missing files         : {int_summary.get('missing', 'N/A')}",
        f"- Corrupted             : {int_summary.get('corrupted', 'N/A')}",
        f"- Unreadable            : {int_summary.get('unreadable', 'N/A')}",
        f"- Unexpected duration   : {int_summary.get('unexpected_duration', 'N/A')}",
        "",
        "## Design Decisions",
        "- **Peak normalization** was chosen over RMS to preserve relative dynamics",
        "  while preventing clipping. Applied identically at training and inference.",
        "- **No blind zero-padding**: frame-level feature aggregation (mean/std) handles",
        "  variable durations naturally, yielding fixed-length vectors regardless of",
        "  minor duration variation.",
        "- **Training ≡ Inference**: the same `audio_loader → audio_cleaner → segmentation`",
        "  code path is used at both training time and inference time.",
    ])
    (reports_dir / "audio_preprocessing_report.md").write_text(preproc_md, encoding="utf-8")

    # --- Feature extraction report ---
    feat_md = "\n".join([
        "# Feature Extraction Report — Week 2",
        "",
        "## Feature Groups",
        "| Feature Group | Count | Description |",
        "|:---|:---:|:---|",
        "| MFCC (13 coeff × mean, std) | 26 | Spectral shape mimicking human auditory perception |",
        "| Chroma (12 pitch classes × mean, std) | 24 | Pitch-class energy distribution |",
        "| Spectral Centroid (mean, std) | 2 | Brightness — frequency centre of mass |",
        "| Spectral Bandwidth (mean, std) | 2 | Spread of frequencies around centroid |",
        "| Spectral Rolloff (mean, std) | 2 | Frequency below which 85% of energy lies |",
        "| Spectral Contrast (7 bands × mean, std) | 14 | Valley-to-peak difference per band |",
        "| RMS Energy (mean, std) | 2 | Loudness / signal power |",
        "| Zero-Crossing Rate (mean, std) | 2 | Noisiness / percussiveness indicator |",
        "| Tempo (BPM) | 1 | Estimated beats per minute |",
        f"| **Total** | **{feat_manifest.get('n_features', 75)}** | |",
        "",
        "## Extraction Summary",
        f"- Tracks attempted  : {feat_manifest.get('total_attempted', 'N/A')}",
        f"- Tracks succeeded  : {feat_manifest.get('total_success', 'N/A')}",
        f"- Tracks failed     : {feat_manifest.get('total_failed', 'N/A')}",
        f"- Sample rate       : {feat_manifest.get('sample_rate', 22050)} Hz",
        f"- Normalization     : {feat_manifest.get('normalization', 'peak')}",
        f"- Segmentation      : {feat_manifest.get('segmentation_mode', 'whole_track')}",
        f"- Output parquet    : `{feat_manifest.get('output_parquet', 'N/A')}`",
    ])
    (reports_dir / "feature_extraction_report.md").write_text(feat_md, encoding="utf-8")

    # --- Performance report ---
    bench = feat_manifest.get("benchmark_100", {})
    perf_md = "\n".join([
        "# Performance Report — Week 2",
        "",
        "## CPU-Only Environment",
        "- Windows 11, 16 logical cores, no CUDA/GPU",
        f"- Parallel workers: {feat_manifest.get('n_workers', 'N/A')}",
        "",
        "## Benchmark (100 tracks)",
        f"- Sequential  : {bench.get('sequential_sec_per_track', 'N/A')} s/track",
        f"- Parallel    : {bench.get('parallel_sec_per_track', 'N/A')} s/track",
        f"- Speedup     : {bench.get('speedup', 'N/A')}×",
        "",
        "## Full Extraction",
        f"- Total time    : {feat_manifest.get('extraction_time_sec', 'N/A')} s",
        f"- Per-track avg : {feat_manifest.get('per_track_sec', 'N/A')} s",
        f"- Tracks        : {feat_manifest.get('total_attempted', 'N/A')}",
    ])
    (reports_dir / "performance_report.md").write_text(perf_md, encoding="utf-8")

    logger.info("Saved all reports to %s", reports_dir)
    pngs = list(figures_dir.glob("*.png"))
    logger.info("Saved %d visualizations to %s", len(pngs), figures_dir)
    print(f"\nReports saved to {reports_dir}")
    print(f"Visualizations saved: {len(pngs)} PNGs to {figures_dir}")


if __name__ == "__main__":
    main()
