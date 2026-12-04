"""Week 2 CLI: Generate feature analysis visualizations and Week 2 reports."""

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

from artistpulse.data.audio_verify import get_fma_track_path, resolve_fma_audio_root
from artistpulse.preprocessing.audio_loader import load_audio
from artistpulse.preprocessing.audio_cleaner import normalize_waveform
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed


def main() -> None:
    cfg = load_config()
    set_seed(cfg["project"]["seed"])
    root = Path(cfg["_project_root"])
    logger = setup_logging("artistpulse.analyze_features", cfg["logging"]["level"], root / cfg["logging"]["log_file"])

    figures_dir = resolve_path(cfg, "week2_figures_dir")
    reports_dir = resolve_path(cfg, "week2_reports_dir")
    figures_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    features_path = root / cfg["features"]["output_parquet"]
    if not features_path.is_file():
        raise FileNotFoundError(f"Feature dataset not found: {features_path}")

    df = pd.read_parquet(features_path)
    success_df = df[df["extraction_status"] == "success"].copy()
    feature_cols = [
        c for c in success_df.columns if c not in {"track_id", "genre_top", "extraction_status", "error_message"}
    ]
    feat_matrix = success_df[feature_cols].astype(float)

    sns.set_theme(style="whitegrid", context="notebook")

    # --- 1. Example audio visualizations (pick one track per genre) ---
    audio_root = resolve_fma_audio_root(root / cfg["datasets"]["fma"]["small_extract_dir"])
    sample_tracks = success_df.groupby("genre_top").first().reset_index()
    example_row = sample_tracks.iloc[0]
    example_path = get_fma_track_path(audio_root, int(example_row["track_id"]))

    loaded = load_audio(example_path, target_sr=22050, mono=True)
    y = normalize_waveform(loaded.waveform, mode="peak")
    sr = loaded.sample_rate
    n_fft = int(cfg["features"]["n_fft"])
    hop_length = int(cfg["features"]["hop_length"])

    # 1a. Waveform
    fig, ax = plt.subplots(figsize=(10, 3))
    librosa.display.waveshow(y, sr=sr, ax=ax)
    ax.set_title(f"Waveform — Track {int(example_row['track_id'])} ({example_row['genre_top']})")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    fig.tight_layout()
    fig.savefig(figures_dir / "example_waveform.png", dpi=150)
    plt.close(fig)

    # 1b. STFT Spectrogram
    D = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop_length)), ref=np.max)
    fig, ax = plt.subplots(figsize=(10, 4))
    img = librosa.display.specshow(D, sr=sr, hop_length=hop_length, x_axis="time", y_axis="hz", ax=ax)
    ax.set_title(f"Spectrogram — Track {int(example_row['track_id'])}")
    fig.colorbar(img, ax=ax, format="%+2.0f dB")
    fig.tight_layout()
    fig.savefig(figures_dir / "example_spectrogram.png", dpi=150)
    plt.close(fig)

    # 1c. Mel spectrogram
    mel = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=n_fft, hop_length=hop_length)
    mel_db = librosa.power_to_db(mel, ref=np.max)
    fig, ax = plt.subplots(figsize=(10, 4))
    img = librosa.display.specshow(mel_db, sr=sr, hop_length=hop_length, x_axis="time", y_axis="mel", ax=ax)
    ax.set_title(f"Mel Spectrogram — Track {int(example_row['track_id'])}")
    fig.colorbar(img, ax=ax, format="%+2.0f dB")
    fig.tight_layout()
    fig.savefig(figures_dir / "example_mel_spectrogram.png", dpi=150)
    plt.close(fig)

    # 1d. MFCC heatmap
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=int(cfg["features"]["n_mfcc"]), n_fft=n_fft, hop_length=hop_length)
    fig, ax = plt.subplots(figsize=(10, 4))
    img = librosa.display.specshow(mfcc, sr=sr, hop_length=hop_length, x_axis="time", ax=ax)
    ax.set_title(f"MFCC — Track {int(example_row['track_id'])}")
    ax.set_ylabel("MFCC Coefficient")
    fig.colorbar(img, ax=ax)
    fig.tight_layout()
    fig.savefig(figures_dir / "example_mfcc_heatmap.png", dpi=150)
    plt.close(fig)

    # 1e. Chroma
    chroma = librosa.feature.chroma_stft(y=y, sr=sr, n_fft=n_fft, hop_length=hop_length)
    fig, ax = plt.subplots(figsize=(10, 4))
    img = librosa.display.specshow(chroma, sr=sr, hop_length=hop_length, x_axis="time", y_axis="chroma", ax=ax)
    ax.set_title(f"Chroma — Track {int(example_row['track_id'])}")
    fig.colorbar(img, ax=ax)
    fig.tight_layout()
    fig.savefig(figures_dir / "example_chroma.png", dpi=150)
    plt.close(fig)

    # --- 2. Feature distribution plots ---
    for feat_name, label in [
        ("spectral_centroid_mean", "Spectral Centroid (Hz)"),
        ("rms_mean", "RMS Energy"),
        ("zcr_mean", "Zero-Crossing Rate"),
    ]:
        if feat_name not in feat_matrix.columns:
            continue
        fig, ax = plt.subplots(figsize=(9, 4))
        for genre in sorted(success_df["genre_top"].unique()):
            vals = feat_matrix.loc[success_df["genre_top"] == genre, feat_name]
            ax.hist(vals, bins=30, alpha=0.5, label=genre)
        ax.set_title(f"Distribution of {label} by Genre")
        ax.set_xlabel(label)
        ax.set_ylabel("Count")
        ax.legend(fontsize=7, ncol=2)
        fig.tight_layout()
        fig.savefig(figures_dir / f"{feat_name}_by_genre.png", dpi=150)
        plt.close(fig)

    # --- 3. Feature correlation heatmap ---
    fig, ax = plt.subplots(figsize=(14, 12))
    corr = feat_matrix.corr()
    sns.heatmap(corr, ax=ax, cmap="coolwarm", center=0, xticklabels=False, yticklabels=False)
    ax.set_title(f"Feature Correlation Heatmap ({len(feature_cols)} features)")
    fig.tight_layout()
    fig.savefig(figures_dir / "feature_correlation_heatmap.png", dpi=150)
    plt.close(fig)

    # --- 4. Genre-grouped box plots for selected features ---
    selected_feats = ["mfcc_1_mean", "spectral_centroid_mean", "tempo_bpm", "rms_mean"]
    available_feats = [f for f in selected_feats if f in feat_matrix.columns]
    if available_feats:
        fig, axes = plt.subplots(1, len(available_feats), figsize=(5 * len(available_feats), 5))
        if len(available_feats) == 1:
            axes = [axes]
        for ax, feat_name in zip(axes, available_feats):
            plot_df = success_df[["genre_top"]].copy()
            plot_df[feat_name] = feat_matrix[feat_name].values
            plot_df.boxplot(column=feat_name, by="genre_top", ax=ax, rot=45)
            ax.set_title(feat_name)
            ax.set_xlabel("")
        fig.suptitle("Selected Features by Genre", y=1.02, fontsize=14)
        fig.tight_layout()
        fig.savefig(figures_dir / "selected_features_by_genre_boxplot.png", dpi=150)
        plt.close(fig)

    # --- 5. Write Week 2 Markdown reports ---
    manifests_dir = resolve_path(cfg, "manifests_dir")
    integrity_summary_path = manifests_dir / "fma_small_integrity_summary.json"
    integrity_summary = json.loads(integrity_summary_path.read_text()) if integrity_summary_path.is_file() else {}

    feat_manifest_path = manifests_dir / "feature_extraction_manifest.json"
    feat_manifest = json.loads(feat_manifest_path.read_text()) if feat_manifest_path.is_file() else {}

    preproc_md = "\n".join([
        "# Audio Preprocessing Report (Week 2)",
        "",
        "## Pipeline Overview",
        "1. **Load** MP3 → `librosa.load()` with FFmpeg backend → 22,050 Hz mono float32.",
        "2. **Validate** waveform: check NaN/Inf, minimum duration, non-silence.",
        "3. **Duration policy**: cap at 30s (truncate tail if longer); reject if < 1s.",
        "4. **Normalize**: peak normalization (divide by max |amplitude|) → consistent scale.",
        "5. **Segment**: whole-track mode for baseline; optional 10s non-overlapping segments.",
        "",
        "## Audio Integrity Summary",
        f"- Total tracks checked: {integrity_summary.get('total_tracks', 'N/A')}",
        f"- Valid (decodable): {integrity_summary.get('valid_tracks', 'N/A')}",
        f"- Invalid: {integrity_summary.get('invalid_tracks', 'N/A')}",
        f"- Missing files: {integrity_summary.get('missing_tracks', 'N/A')}",
        f"- Zero-byte files: {integrity_summary.get('zero_byte_tracks', 'N/A')}",
        f"- Unreadable: {integrity_summary.get('unreadable_tracks', 'N/A')}",
        f"- Unexpected duration: {integrity_summary.get('unexpected_duration_tracks', 'N/A')}",
        "",
        "## Design Decisions",
        "- **Peak normalization** was chosen over RMS because it preserves relative dynamics",
        "  (quiet vs loud passages) while ensuring no clipping. The same transform is applied",
        "  identically at training and inference time.",
        "- **No blind zero-padding**: FMA Small tracks are ~30s. Rather than padding short",
        "  tracks to exactly 30s (which would add silence artifacts), we use the natural",
        "  duration and extract frame-level features that are then aggregated (mean/std).",
        "  This yields fixed-length feature vectors regardless of minor duration variation.",
    ])
    (reports_dir / "audio_preprocessing_report.md").write_text(preproc_md, encoding="utf-8")

    feat_md = "\n".join([
        "# Feature Extraction Report (Week 2)",
        "",
        "## Extracted Features",
        "| Feature Group | Count | Description |",
        "| :--- | :---: | :--- |",
        "| MFCC (13 coefficients × mean, std) | 26 | Spectral shape of sound; mimics human auditory perception |",
        "| Chroma (12 pitch classes × mean, std) | 24 | Pitch-class energy distribution (C, C#, … B) |",
        "| Spectral Centroid (mean, std) | 2 | 'Brightness' — frequency centre of mass |",
        "| Spectral Bandwidth (mean, std) | 2 | Spread of frequencies around centroid |",
        "| Spectral Rolloff (mean, std) | 2 | Frequency below which 85% of energy lies |",
        "| Spectral Contrast (7 bands × mean, std) | 14 | Valley-to-peak difference per frequency band |",
        "| RMS Energy (mean, std) | 2 | Loudness / signal power |",
        "| Zero-Crossing Rate (mean, std) | 2 | Noisiness / percussiveness indicator |",
        "| Tempo (BPM) | 1 | Estimated beats per minute |",
        f"| **Total** | **{feat_manifest.get('n_features', 'N/A')}** | |",
        "",
        "## Extraction Summary",
        f"- Tracks attempted: {feat_manifest.get('total_attempted', 'N/A')}",
        f"- Tracks succeeded: {feat_manifest.get('total_success', 'N/A')}",
        f"- Tracks failed: {feat_manifest.get('total_failed', 'N/A')}",
        f"- Sample rate: {feat_manifest.get('sample_rate', 'N/A')} Hz",
        f"- Normalization: {feat_manifest.get('normalization', 'N/A')}",
        f"- Segmentation: {feat_manifest.get('segmentation_mode', 'N/A')}",
        f"- Output: `{feat_manifest.get('output_parquet', 'N/A')}`",
    ])
    (reports_dir / "feature_extraction_report.md").write_text(feat_md, encoding="utf-8")

    perf_md = "\n".join([
        "# Performance Report (Week 2)",
        "",
        "## Benchmark Results",
        f"- Benchmark tracks: {feat_manifest.get('benchmark', {}).get('n_tracks', 'N/A')}",
        f"- Sequential: {feat_manifest.get('benchmark', {}).get('sequential_sec_per_track', 'N/A')} s/track",
        f"- Parallel ({feat_manifest.get('n_workers', 'N/A')} workers): {feat_manifest.get('benchmark', {}).get('parallel_sec_per_track', 'N/A')} s/track",
        f"- Speedup: {feat_manifest.get('benchmark', {}).get('speedup', 'N/A')}×",
        "",
        "## Full Extraction",
        f"- Total time: {feat_manifest.get('extraction_time_sec', 'N/A')} seconds",
        f"- Per-track: {feat_manifest.get('per_track_sec', 'N/A')} seconds",
        f"- Workers: {feat_manifest.get('n_workers', 'N/A')}",
    ])
    (reports_dir / "performance_report.md").write_text(perf_md, encoding="utf-8")

    logger.info("Saved all Week 2 reports and %d visualizations to %s", len(list(figures_dir.glob("*.png"))), figures_dir)


if __name__ == "__main__":
    main()
