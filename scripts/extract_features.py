"""Week 2 CLI: Extract audio features from all valid FMA Small tracks."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from joblib import Parallel, delayed

from artistpulse.data.audio_verify import get_fma_track_path, resolve_fma_audio_root
from artistpulse.data.fma_metadata import extract_fma_small_metadata, load_fma_tracks
from artistpulse.features.feature_aggregation import extract_track_features
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed


def _find_tracks_csv(base_dir: Path) -> Path:
    for candidate in (base_dir / "tracks.csv", base_dir / "fma_metadata" / "tracks.csv"):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"tracks.csv not found under {base_dir}")


def main() -> None:
    cfg = load_config()
    set_seed(cfg["project"]["seed"])
    root = Path(cfg["_project_root"])
    logger = setup_logging(
        "artistpulse.extract_features",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )

    audio_cfg = cfg["audio"]
    features_cfg = cfg["features"]
    manifests_dir = resolve_path(cfg, "manifests_dir")

    tracks_csv = _find_tracks_csv(root / cfg["datasets"]["fma"]["metadata_extract_dir"])
    fma_small_df = extract_fma_small_metadata(load_fma_tracks(tracks_csv))
    audio_root = resolve_fma_audio_root(root / cfg["datasets"]["fma"]["small_extract_dir"])

    # Filter to decodable tracks from integrity manifest
    integrity_csv = manifests_dir / "fma_small_integrity.csv"
    if integrity_csv.is_file():
        integrity = pd.read_csv(integrity_csv)
        valid_ids = set(integrity.loc[integrity["decode_success"] == True, "track_id"].astype(int))
        fma_small_df = fma_small_df[fma_small_df["track_id"].isin(valid_ids)].reset_index(drop=True)
        logger.info("Filtered to %d decodable tracks from integrity manifest.", len(fma_small_df))
    else:
        logger.warning("Integrity manifest not found at %s; processing all %d tracks.", integrity_csv, len(fma_small_df))

    # Check for already-extracted output to support resuming
    output_parquet = root / features_cfg["output_parquet"]
    output_csv = root / features_cfg["output_csv"]
    already_done: set[int] = set()
    if output_parquet.is_file():
        try:
            existing = pd.read_parquet(output_parquet)
            already_done = set(existing.loc[existing["extraction_status"] == "success", "track_id"].astype(int))
            logger.info("Resuming: %d tracks already extracted.", len(already_done))
        except Exception:
            pass

    pending = fma_small_df[~fma_small_df["track_id"].isin(already_done)].reset_index(drop=True)
    if len(pending) == 0:
        logger.info("All tracks already extracted. Nothing to do.")
        return

    n_workers = int(features_cfg.get("n_workers", 8))
    logger.info(
        "Extracting features for %d tracks (%d already done) using %d workers...",
        len(pending), len(already_done), n_workers,
    )

    # --- Benchmark on small subset first ---
    benchmark_size = min(20, len(pending))
    benchmark_rows = pending.head(benchmark_size)
    t0 = time.perf_counter()
    for _, row in benchmark_rows.iterrows():
        extract_track_features(
            int(row["track_id"]),
            get_fma_track_path(audio_root, int(row["track_id"])),
            str(row["genre_top"]),
            audio_cfg,
            features_cfg,
        )
    seq_time = time.perf_counter() - t0
    seq_per_track = seq_time / benchmark_size

    t1 = time.perf_counter()
    Parallel(n_jobs=n_workers, backend="loky", batch_size=4)(
        delayed(extract_track_features)(
            int(row["track_id"]),
            get_fma_track_path(audio_root, int(row["track_id"])),
            str(row["genre_top"]),
            audio_cfg,
            features_cfg,
        )
        for _, row in benchmark_rows.iterrows()
    )
    par_time = time.perf_counter() - t1
    par_per_track = par_time / benchmark_size
    speedup = seq_per_track / par_per_track if par_per_track > 0 else 1.0
    est_total_min = (par_per_track * len(pending)) / 60.0

    logger.info(
        "Benchmark (%d tracks): seq=%.2fs/track, par(%d)=%.2fs/track, speedup=%.1fx, est_total=%.1f min",
        benchmark_size, seq_per_track, n_workers, par_per_track, speedup, est_total_min,
    )

    # --- Full parallel extraction ---
    t_start = time.perf_counter()
    results = Parallel(n_jobs=n_workers, backend="loky", batch_size=8, verbose=5)(
        delayed(extract_track_features)(
            int(row["track_id"]),
            get_fma_track_path(audio_root, int(row["track_id"])),
            str(row["genre_top"]),
            audio_cfg,
            features_cfg,
        )
        for _, row in pending.iterrows()
    )
    t_elapsed = time.perf_counter() - t_start
    logger.info("Feature extraction completed in %.1f seconds (%.2f s/track).", t_elapsed, t_elapsed / len(pending))

    new_df = pd.DataFrame(results)

    # Merge with any previously extracted data
    if already_done:
        existing_df = pd.read_parquet(output_parquet)
        full_df = pd.concat([existing_df, new_df], ignore_index=True).drop_duplicates(subset="track_id", keep="last")
    else:
        full_df = new_df

    full_df = full_df.sort_values("track_id").reset_index(drop=True)

    # Save outputs
    output_parquet.parent.mkdir(parents=True, exist_ok=True)
    full_df.to_parquet(output_parquet, index=False)
    full_df.to_csv(output_csv, index=False)
    logger.info("Saved feature dataset: %s (%d rows, %d columns).", output_parquet, len(full_df), len(full_df.columns))

    # Feature extraction manifest
    success_mask = full_df["extraction_status"] == "success"
    feature_cols = [
        c for c in full_df.columns if c not in {"track_id", "genre_top", "extraction_status", "error_message"}
    ]
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_attempted": int(len(full_df)),
        "total_success": int(success_mask.sum()),
        "total_failed": int((~success_mask).sum()),
        "n_features": len(feature_cols),
        "feature_columns": feature_cols,
        "sample_rate": int(audio_cfg["sample_rate"]),
        "normalization": str(audio_cfg.get("normalization", "peak")),
        "segmentation_mode": str(audio_cfg.get("segmentation_mode", "whole_track")),
        "n_mfcc": int(features_cfg["n_mfcc"]),
        "n_chroma": int(features_cfg["n_chroma"]),
        "n_fft": int(features_cfg["n_fft"]),
        "hop_length": int(features_cfg["hop_length"]),
        "n_workers": n_workers,
        "extraction_time_sec": round(t_elapsed, 2),
        "per_track_sec": round(t_elapsed / max(len(pending), 1), 3),
        "benchmark": {
            "n_tracks": benchmark_size,
            "sequential_sec_per_track": round(seq_per_track, 3),
            "parallel_sec_per_track": round(par_per_track, 3),
            "speedup": round(speedup, 2),
        },
        "output_parquet": str(output_parquet.relative_to(root)),
        "output_csv": str(output_csv.relative_to(root)),
    }
    (manifests_dir / "feature_extraction_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    logger.info("Saved feature extraction manifest.")

    # Log failures
    failed = full_df[~success_mask]
    if len(failed) > 0:
        logger.warning("%d tracks failed feature extraction:", len(failed))
        for _, row in failed.head(20).iterrows():
            logger.warning("  track_id=%s: %s", row["track_id"], row["error_message"])


if __name__ == "__main__":
    main()
