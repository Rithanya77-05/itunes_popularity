"""
Week 2 Script: Extract audio features from all verified selected FMA tracks.

Pipeline per track:
  load → mono/resample → validate → duration-policy → peak-normalize
  → segment → extract 75 features → aggregate → save

Supports:
  - Resume (skips tracks already in output parquet)
  - Benchmark on first 100 tracks before full run
  - Configurable parallelism via config.yaml features.n_workers
  - Saves parquet + CSV + feature manifest

Output:
  data/processed/fma_features.parquet
  data/processed/fma_features.csv
  data/manifests/fma_feature_manifest.json
"""

from __future__ import annotations

import ctypes
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path


def _get_process_rss_mb() -> float:
    """Return current process resident set size (RSS) in MB on Windows."""
    try:
        import ctypes.wintypes as wt

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", wt.DWORD),
                ("PageFaultCount", wt.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        pmc = PROCESS_MEMORY_COUNTERS()
        pmc.cb = ctypes.sizeof(pmc)
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(pmc), pmc.cb):
            return round(pmc.WorkingSetSize / (1024 * 1024), 2)
    except Exception:
        pass
    return 0.0

import pandas as pd
from joblib import Parallel, delayed

from artistpulse.data.audio_verify import get_fma_track_path, resolve_fma_audio_root
from artistpulse.features.feature_aggregation import extract_track_features
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed


def _resolve_audio_dir(root: Path) -> Path:
    """Return the directory containing the 000-155 subfolders."""
    # New layout: data/raw/fma_small/{000,001,...}
    new_layout = root / "data" / "raw" / "fma_small"
    if new_layout.is_dir() and any(new_layout.iterdir()):
        return new_layout
    # Legacy full-archive layout: data/raw/fma/fma_small/fma_small/
    legacy = root / "data" / "raw" / "fma" / "fma_small"
    return resolve_fma_audio_root(legacy)


def main() -> None:
    cfg = load_config()
    set_seed(cfg["project"]["seed"])
    root = Path(cfg["_project_root"])
    logger = setup_logging(
        "artistpulse.extract_features_selected",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )

    audio_cfg = cfg["audio"]
    features_cfg = cfg["features"]
    manifests_dir = resolve_path(cfg, "manifests_dir")

    # Load selection + filter to integrity-verified tracks
    selection_csv = manifests_dir / "fma_selected_3000.csv"
    sel_df = pd.read_csv(selection_csv)
    logger.info("Loaded %d selected tracks.", len(sel_df))

    integrity_csv = manifests_dir / "fma_audio_integrity.csv"
    if integrity_csv.is_file():
        int_df = pd.read_csv(integrity_csv)
        valid_ids = set(int_df.loc[int_df["status"] == "valid", "track_id"].astype(int))
        sel_df = sel_df[sel_df["track_id"].isin(valid_ids)].reset_index(drop=True)
        logger.info("After integrity filter: %d valid tracks.", len(sel_df))
    else:
        logger.warning("No integrity CSV found — processing all selected tracks.")

    audio_dir = _resolve_audio_dir(root)
    logger.info("Audio root: %s", audio_dir)

    # Resume support
    out_parquet = root / features_cfg["output_parquet"]
    out_csv = root / features_cfg["output_csv"]
    already_done: set[int] = set()
    if out_parquet.is_file():
        try:
            existing = pd.read_parquet(out_parquet)
            already_done = set(
                existing.loc[existing["extraction_status"] == "success", "track_id"].astype(int)
            )
            logger.info("Resume: %d tracks already extracted.", len(already_done))
        except Exception:
            pass

    pending = sel_df[~sel_df["track_id"].isin(already_done)].reset_index(drop=True)
    if len(pending) == 0:
        logger.info("All tracks already extracted. Nothing to do.")
        return

    n_workers = int(features_cfg.get("n_workers", 8))
    logger.info(
        "Pending: %d tracks  |  already done: %d  |  workers: %d",
        len(pending), len(already_done), n_workers,
    )

    def _extract(row):
        tid = int(row["track_id"])
        path = audio_dir / f"{tid:06d}"[:3] / f"{tid:06d}.mp3"
        if not path.is_file():
            # Try get_fma_track_path helper as fallback
            path = get_fma_track_path(audio_dir, tid)
        return extract_track_features(
            track_id=tid,
            file_path=path,
            genre_top=str(row["genre_top"]),
            audio_cfg=audio_cfg,
            features_cfg=features_cfg,
        )

    def _save_checkpoint(accumulated_df: pd.DataFrame) -> None:
        if already_done and out_parquet.is_file():
            old_df = pd.read_parquet(out_parquet)
            merged = pd.concat([old_df, accumulated_df], ignore_index=True).drop_duplicates(
                subset="track_id", keep="last"
            )
        else:
            merged = accumulated_df.drop_duplicates(subset="track_id", keep="last")
        merged = merged.sort_values("track_id").reset_index(drop=True)
        out_parquet.parent.mkdir(parents=True, exist_ok=True)
        merged.to_parquet(out_parquet, index=False)
        merged.to_csv(out_csv, index=False)

    # --- Batch 1: Benchmark 100 tracks (sequential vs parallel) ---
    bench100_size = min(100, len(pending))
    bench100_rows = pending.head(bench100_size).to_dict("records")

    logger.info("Batch 1 Benchmark: sequential on %d tracks ...", bench100_size)
    t0 = time.perf_counter()
    for row in bench100_rows:
        _extract(row)
    seq_time = time.perf_counter() - t0
    seq_per_track = seq_time / max(bench100_size, 1)

    logger.info("Batch 1 Benchmark: parallel (%d workers) on %d tracks ...", n_workers, bench100_size)
    t1 = time.perf_counter()
    batch100_results = Parallel(n_jobs=n_workers, backend="loky", batch_size=8)(
        delayed(_extract)(row) for row in bench100_rows
    )
    par_100_time = time.perf_counter() - t1
    par_100_per_track = par_100_time / max(bench100_size, 1)
    speedup_100 = seq_per_track / max(par_100_per_track, 1e-6)
    rss_100_mb = _get_process_rss_mb()

    accumulated_results = list(batch100_results)
    _save_checkpoint(pd.DataFrame(accumulated_results))
    parquet_100_kb = round(out_parquet.stat().st_size / 1024, 2) if out_parquet.is_file() else 0.0

    logger.info(
        "Batch 1 (100 tracks): seq=%.3fs/track, par=%.3fs/track, speedup=%.2fx, rss=%.1fMB, parquet=%.1fKB",
        seq_per_track, par_100_per_track, speedup_100, rss_100_mb, parquet_100_kb,
    )

    # --- Batch 2: 500 tracks (parallel) ---
    rem_after_100 = pending.iloc[bench100_size:]
    bench500_size = min(500, len(rem_after_100))
    par_500_time = 0.0
    par_500_per_track = 0.0
    rss_500_mb = rss_100_mb
    parquet_500_kb = parquet_100_kb
    if bench500_size > 0:
        logger.info("Batch 2: parallel (%d workers) on %d tracks ...", n_workers, bench500_size)
        t2 = time.perf_counter()
        batch500_results = Parallel(n_jobs=n_workers, backend="loky", batch_size=16, verbose=5)(
            delayed(_extract)(row) for row in rem_after_100.head(bench500_size).to_dict("records")
        )
        par_500_time = time.perf_counter() - t2
        par_500_per_track = par_500_time / bench500_size
        rss_500_mb = _get_process_rss_mb()
        accumulated_results.extend(batch500_results)
        _save_checkpoint(pd.DataFrame(accumulated_results))
        parquet_500_kb = round(out_parquet.stat().st_size / 1024, 2) if out_parquet.is_file() else 0.0
        logger.info(
            "Batch 2 (%d tracks): par=%.3fs/track, total=%.1fs, rss=%.1fMB, parquet=%.1fKB",
            bench500_size, par_500_per_track, par_500_time, rss_500_mb, parquet_500_kb,
        )

    # --- Batch 3: Remaining tracks (parallel) ---
    rem_final = rem_after_100.iloc[bench500_size:]
    t_rem_elapsed = 0.0
    if len(rem_final) > 0:
        logger.info("Batch 3: extracting remaining %d tracks ...", len(rem_final))
        t_start = time.perf_counter()
        rem_results = Parallel(n_jobs=n_workers, backend="loky", batch_size=16, verbose=5)(
            delayed(_extract)(row) for row in rem_final.to_dict("records")
        )
        t_rem_elapsed = time.perf_counter() - t_start
        accumulated_results.extend(rem_results)
        _save_checkpoint(pd.DataFrame(accumulated_results))

    t_elapsed = par_100_time + par_500_time + t_rem_elapsed
    rss_final_mb = _get_process_rss_mb()
    logger.info(
        "Extraction done in %.1f s parallel total (%.3f s/track).",
        t_elapsed, t_elapsed / max(len(pending), 1),
    )

    full_df = pd.read_parquet(out_parquet).sort_values("track_id").reset_index(drop=True)
    full_df.to_parquet(out_parquet, index=False)
    full_df.to_csv(out_csv, index=False)

    success = full_df["extraction_status"] == "success"
    feature_cols = [
        c for c in full_df.columns
        if c not in {"track_id", "genre_top", "extraction_status", "error_message"}
    ]

    # Save per-track feature manifest CSV (Task 6 requirement)
    feat_manifest_csv = manifests_dir / "fma_feature_manifest.csv"
    full_df[["track_id", "genre_top", "extraction_status", "error_message"]].to_csv(
        feat_manifest_csv, index=False
    )

    logger.info(
        "Saved feature dataset: %d rows, %d columns (%d success, %d failed) → %s",
        len(full_df), len(full_df.columns), success.sum(), (~success).sum(), out_parquet,
    )

    # Feature manifest JSON
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_attempted": int(len(full_df)),
        "total_success": int(success.sum()),
        "total_failed": int((~success).sum()),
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
        "process_rss_mb": rss_final_mb,
        "output_parquet_bytes": out_parquet.stat().st_size if out_parquet.is_file() else 0,
        "output_csv_bytes": out_csv.stat().st_size if out_csv.is_file() else 0,
        "benchmark_100": {
            "n_tracks": bench100_size,
            "sequential_total_sec": round(seq_time, 2),
            "sequential_sec_per_track": round(seq_per_track, 3),
            "parallel_total_sec": round(par_100_time, 2),
            "parallel_sec_per_track": round(par_100_per_track, 3),
            "speedup": round(speedup_100, 2),
            "rss_mb": rss_100_mb,
            "parquet_kb": parquet_100_kb,
        },
        "benchmark_500": {
            "n_tracks": bench500_size,
            "parallel_total_sec": round(par_500_time, 2),
            "parallel_sec_per_track": round(par_500_per_track, 3),
            "rss_mb": rss_500_mb,
            "parquet_kb": parquet_500_kb,
        },
        "output_parquet": str(out_parquet.relative_to(root)),
        "output_csv": str(out_csv.relative_to(root)),
        "feature_manifest_csv": str(feat_manifest_csv.relative_to(root)),
    }
    mpath = manifests_dir / "fma_feature_manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    logger.info("Saved feature manifest → %s", mpath)

    # Report failures
    failed_df = full_df[~success]
    if len(failed_df) > 0:
        logger.warning("%d tracks failed extraction:", len(failed_df))
        for _, row in failed_df.head(20).iterrows():
            logger.warning("  track_id=%s : %s", row["track_id"], row["error_message"])

    print(f"\n=== Feature Extraction Summary ===")
    print(f"  Tracks attempted: {len(full_df)}")
    print(f"  Succeeded       : {success.sum()}")
    print(f"  Failed          : {(~success).sum()}")
    print(f"  Feature columns : {len(feature_cols)}")
    print(f"  Output parquet  : {out_parquet}")


if __name__ == "__main__":
    main()
