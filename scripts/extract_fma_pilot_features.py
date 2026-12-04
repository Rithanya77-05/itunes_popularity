"""Extract a deterministic, CPU-friendly 100-track FMA feature pilot."""

from __future__ import annotations

import hashlib
import json
import logging
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from artistpulse.data.audio_verify import get_fma_track_path, resolve_fma_audio_root
from artistpulse.features.feature_aggregation import extract_track_features
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

PILOT_TRACK_COUNT = 100
PILOT_SEED = 42
EXPECTED_GENRES = frozenset(
    {
        "Electronic",
        "Experimental",
        "Folk",
        "Hip-Hop",
        "Instrumental",
        "International",
        "Pop",
        "Rock",
    }
)
METADATA_COLUMNS = ("track_id", "genre_top", "extraction_status", "error_message")
FeatureExtractor = Callable[..., dict[str, Any]]


def select_pilot_tracks(
    selection: pd.DataFrame,
    seed: int = PILOT_SEED,
    n_tracks: int = PILOT_TRACK_COUNT,
) -> pd.DataFrame:
    """Choose a reproducible 12/13-track-per-genre pilot without changing splits."""
    required = {"track_id", "genre_top"}
    missing_columns = required - set(selection.columns)
    if missing_columns:
        raise ValueError(f"Selection is missing columns: {sorted(missing_columns)}")
    if n_tracks < len(EXPECTED_GENRES):
        raise ValueError("Pilot size must allow at least one track from every genre.")
    if selection["track_id"].duplicated().any():
        raise ValueError("Selection contains duplicate track IDs.")

    normalized = selection.copy().reset_index(drop=True)
    normalized["track_id"] = pd.to_numeric(normalized["track_id"], errors="raise").astype(int)
    genres = set(normalized["genre_top"].dropna().astype(str))
    if genres != EXPECTED_GENRES:
        raise ValueError(
            f"Expected all eight FMA genres; missing={sorted(EXPECTED_GENRES - genres)}, "
            f"unexpected={sorted(genres - EXPECTED_GENRES)}"
        )
    if n_tracks > len(normalized):
        raise ValueError(f"Cannot select {n_tracks} tracks from {len(normalized)} rows.")

    rng = np.random.default_rng(seed)
    base_count, remainder = divmod(n_tracks, len(EXPECTED_GENRES))
    genres_with_extra = set(
        rng.choice(sorted(EXPECTED_GENRES), size=remainder, replace=False).tolist()
    )
    selected_groups: list[pd.DataFrame] = []
    for genre in sorted(EXPECTED_GENRES):
        group = (
            normalized.loc[normalized["genre_top"].astype(str) == genre]
            .sort_values("track_id", kind="mergesort")
            .reset_index(drop=True)
        )
        count = base_count + int(genre in genres_with_extra)
        if len(group) < count:
            raise ValueError(f"Genre '{genre}' has only {len(group)} tracks; {count} are required.")
        positions = rng.choice(len(group), size=count, replace=False)
        selected_groups.append(group.iloc[positions])

    return (
        pd.concat(selected_groups, ignore_index=True)
        .sort_values("track_id", kind="mergesort")
        .reset_index(drop=True)
    )


def extract_pilot_records(
    pilot: pd.DataFrame,
    audio_root: Path,
    audio_cfg: dict[str, Any],
    features_cfg: dict[str, Any],
    logger: logging.Logger | None = None,
    extractor: FeatureExtractor = extract_track_features,
) -> tuple[list[dict[str, Any]], float]:
    """Attempt each pilot track once, retaining failed attempts as explicit rows."""
    records: list[dict[str, Any]] = []
    started = time.perf_counter()
    for index, row in enumerate(pilot.to_dict("records"), start=1):
        track_id = int(row["track_id"])
        genre = str(row["genre_top"])
        path = get_fma_track_path(audio_root, track_id)
        try:
            record = extractor(
                track_id=track_id,
                file_path=path,
                genre_top=genre,
                audio_cfg=audio_cfg,
                features_cfg=features_cfg,
            )
        except Exception as exc:
            record = {
                "extraction_status": "failed",
                "error_message": f"{type(exc).__name__}: {exc}",
            }

        if record.get("extraction_status") not in {"success", "failed"}:
            record["extraction_status"] = "failed"
            record["error_message"] = (
                str(record.get("error_message") or "Extractor returned an invalid status.")
            )
        record["track_id"] = track_id
        record["genre_top"] = genre
        record["error_message"] = str(record.get("error_message") or "")
        records.append(record)

        if logger and (index % 10 == 0 or record["extraction_status"] == "failed"):
            logger.info(
                "Pilot progress: %d/%d attempted; %d succeeded, %d failed",
                index,
                len(pilot),
                sum(r["extraction_status"] == "success" for r in records),
                sum(r["extraction_status"] == "failed" for r in records),
            )
        if logger and record["extraction_status"] == "failed":
            logger.warning(
                "Feature extraction failed for track_id=%d: %s",
                track_id,
                record["error_message"],
            )
    return records, time.perf_counter() - started


def _resolve_audio_root(root: Path, configured_extract_dir: Path, track_id: int) -> Path:
    candidates = (
        root / "data" / "raw" / "fma_small",
        resolve_fma_audio_root(configured_extract_dir),
    )
    for candidate in candidates:
        if get_fma_track_path(candidate, track_id).is_file():
            return candidate
    expected = [str(get_fma_track_path(candidate, track_id)) for candidate in candidates]
    raise FileNotFoundError(f"No local audio file found for track {track_id}: {expected}")


def _build_feature_frame(
    records: list[dict[str, Any]],
    features_cfg: dict[str, Any],
) -> tuple[pd.DataFrame, list[str], dict[str, Any]]:
    successful = [record for record in records if record["extraction_status"] == "success"]
    feature_columns: list[str] = []
    validation_errors: list[str] = []
    if successful:
        feature_columns = [key for key in successful[0] if key not in METADATA_COLUMNS]
        expected_count = (
            2 * int(features_cfg["n_mfcc"])
            + 2 * int(features_cfg["n_chroma"])
            + 25
        )
        if len(feature_columns) != expected_count:
            validation_errors.append(
                f"Expected {expected_count} features, got {len(feature_columns)}."
            )
        expected_names = set(feature_columns)
        for record in successful:
            actual_names = {key for key in record if key not in METADATA_COLUMNS}
            if actual_names != expected_names:
                validation_errors.append(
                    f"Track {record['track_id']} returned an inconsistent feature schema."
                )
                break
    else:
        expected_count = (
            2 * int(features_cfg["n_mfcc"])
            + 2 * int(features_cfg["n_chroma"])
            + 25
        )
        validation_errors.append("No tracks succeeded; feature dimensions could not be verified.")

    rows = []
    for record in records:
        rows.append(
            {
                **{column: record.get(column, "") for column in METADATA_COLUMNS},
                **{column: record.get(column, np.nan) for column in feature_columns},
            }
        )
    frame = pd.DataFrame(rows, columns=[*METADATA_COLUMNS, *feature_columns])
    successful_frame = frame.loc[frame["extraction_status"] == "success", feature_columns]
    complete_success_features = bool(
        successful and not successful_frame.isna().to_numpy().any()
    )
    finite_success_features = bool(
        successful
        and np.isfinite(successful_frame.to_numpy(dtype=np.float64)).all()
    )
    failed_have_errors = all(
        bool(record["error_message"])
        for record in records
        if record["extraction_status"] == "failed"
    )
    if successful and not complete_success_features:
        validation_errors.append("Successful tracks contain missing feature values.")
    if successful and not finite_success_features:
        validation_errors.append("Successful tracks contain non-finite feature values.")
    if not failed_have_errors:
        validation_errors.append("At least one failed track has no recorded error.")

    validation = {
        "expected_feature_count": expected_count,
        "actual_feature_count": len(feature_columns),
        "feature_dimensions_valid": bool(
            successful and len(feature_columns) == expected_count and not validation_errors
        ),
        "successful_feature_values_complete": complete_success_features,
        "successful_feature_values_finite": finite_success_features,
        "failed_tracks_have_error_messages": failed_have_errors,
        "validation_errors": validation_errors,
    }
    return frame, feature_columns, validation


def _write_report(
    report_path: Path,
    manifest: dict[str, Any],
    frame: pd.DataFrame,
    feature_columns: list[str],
) -> None:
    sample_columns = [
        column
        for column in (
            "track_id",
            "genre_top",
            "extraction_status",
            "mfcc_1_mean",
            "chroma_1_mean",
            "spectral_centroid_mean",
            "tempo_bpm",
        )
        if column in frame.columns
    ]
    lines = [
        "# FMA 100-Track Feature Pilot",
        "",
        f"- Generated (UTC): {manifest['generated_at_utc']}",
        f"- Attempted: {manifest['total_attempted']} | succeeded: {manifest['total_success']} | failed: {manifest['total_failed']}",
        f"- Runtime: {manifest['total_runtime_sec']:.2f} s total; {manifest['average_sec_per_track']:.3f} s per attempted track",
        f"- Selection: seed {manifest['seed']}, balanced across all eight genres",
        f"- Preprocessing: mono, {manifest['preprocessing']['sample_rate_hz']} Hz, peak-normalized, up to 30 seconds; originals unchanged",
        "",
        "## Genre counts",
        "",
    ]
    for genre, count in manifest["genre_distribution"].items():
        lines.append(f"- {genre}: {count}")
    lines.extend(["", "## Feature calculations", ""])
    lines.extend(
        [
            "- MFCC: 13 coefficients; per-track mean and standard deviation across frames.",
            "- Chroma STFT: 12 pitch classes; per-track mean and standard deviation.",
            "- Spectral centroid, bandwidth, and rolloff: frame-wise mean and standard deviation.",
            "- Spectral contrast: seven bands (six contrast bands plus high-frequency band); mean and standard deviation.",
            "- RMS energy and zero-crossing rate: frame-wise mean and standard deviation.",
            "- Tempo: first global tempo estimate returned by Librosa, in BPM.",
            f"- FFT: `n_fft={manifest['n_fft']}`, `hop_length={manifest['hop_length']}`.",
            "",
            "## Validation",
            "",
        ]
    )
    for key, value in manifest["validation"].items():
        if key != "validation_errors":
            lines.append(f"- {key}: {value}")
    for error in manifest["validation"]["validation_errors"]:
        lines.append(f"- Validation issue: {error}")
    lines.extend(["", "## Sample rows", ""])
    if sample_columns:
        lines.append("| " + " | ".join(sample_columns) + " |")
        lines.append("| " + " | ".join("---" for _ in sample_columns) + " |")
        for row in frame.loc[:, sample_columns].head(5).to_dict("records"):
            values = []
            for column in sample_columns:
                value = row[column]
                if pd.isna(value):
                    values.append("")
                elif isinstance(value, (float, np.floating)):
                    values.append(f"{float(value):.6g}")
                else:
                    values.append(str(value))
            lines.append("| " + " | ".join(values) + " |")
    lines.extend(["", "## Feature columns", "", ", ".join(f"`{name}`" for name in feature_columns) or "(none)", ""])
    if manifest["failed_tracks"]:
        lines.extend(["## Failed tracks", ""])
        for failure in manifest["failed_tracks"]:
            lines.append(
                f"- {failure['track_id']} ({failure['genre_top']}): {failure['error_message']}"
            )
        lines.append("")
    lines.extend(
        [
            "No feature extraction beyond this 100-track pilot and no model training were run.",
            "",
        ]
    )
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    run_started = time.perf_counter()
    cfg = load_config()
    root = Path(cfg["_project_root"])
    manifests_dir = resolve_path(cfg, "manifests_dir")
    processed_dir = resolve_path(cfg, "processed_dir")
    reports_dir = resolve_path(cfg, "week2_reports_dir")
    logs_dir = resolve_path(cfg, "logs_dir")

    selection_path = manifests_dir / "fma_selected_3000.csv"
    integrity_path = manifests_dir / "fma_audio_integrity.csv"
    output_path = processed_dir / "fma_pilot_100_features.csv"
    manifest_path = processed_dir / "fma_pilot_100_manifest.json"
    report_path = reports_dir / "fma_pilot_100_feature_extraction.md"
    log_path = logs_dir / "fma_pilot_100_feature_extraction.log"
    existing_outputs = [
        path for path in (output_path, manifest_path, report_path, log_path) if path.exists()
    ]
    if existing_outputs:
        raise FileExistsError(
            "Refusing to overwrite existing pilot outputs: "
            + ", ".join(str(path) for path in existing_outputs)
        )

    if not selection_path.is_file() or not integrity_path.is_file():
        raise FileNotFoundError("Selected-track and audio-integrity manifests are required.")
    selection = pd.read_csv(selection_path)
    integrity = pd.read_csv(integrity_path)
    if "status" not in integrity or not {"track_id", "genre_top"}.issubset(selection.columns):
        raise ValueError("Selection or integrity manifest has an unexpected schema.")

    valid_ids = set(integrity.loc[integrity["status"] == "valid", "track_id"].astype(int))
    eligible = selection.loc[selection["track_id"].astype(int).isin(valid_ids)].copy()
    if len(eligible) != 2997:
        raise ValueError(f"Expected 2,997 integrity-valid selected tracks, got {len(eligible)}.")
    if eligible["track_id"].duplicated().any():
        raise ValueError("Eligible selection contains duplicate track IDs.")

    pilot = select_pilot_tracks(eligible, seed=PILOT_SEED, n_tracks=PILOT_TRACK_COUNT)
    repeated = select_pilot_tracks(eligible, seed=PILOT_SEED, n_tracks=PILOT_TRACK_COUNT)
    reproducible = pilot["track_id"].tolist() == repeated["track_id"].tolist()
    if not reproducible:
        raise RuntimeError("Seeded pilot selection was not reproducible.")

    configured_audio_dir = Path(cfg["datasets"]["fma"]["small_extract_dir"])
    if not configured_audio_dir.is_absolute():
        configured_audio_dir = root / configured_audio_dir
    audio_root = _resolve_audio_root(
        root, configured_audio_dir, int(pilot.iloc[0]["track_id"])
    )
    logger = setup_logging(
        "artistpulse.feature_pilot",
        cfg["logging"]["level"],
        log_path,
    )
    logger.info(
        "Starting fixed %d-track pilot with seed %d from %d eligible tracks; audio root=%s",
        PILOT_TRACK_COUNT,
        PILOT_SEED,
        len(eligible),
        audio_root,
    )

    missing_audio = [
        int(row.track_id)
        for row in pilot.itertuples(index=False)
        if not get_fma_track_path(audio_root, int(row.track_id)).is_file()
    ]
    records, extraction_elapsed = extract_pilot_records(
        pilot=pilot,
        audio_root=audio_root,
        audio_cfg=dict(cfg["audio"]),
        features_cfg=dict(cfg["features"]),
        logger=logger,
    )
    if len(records) != PILOT_TRACK_COUNT:
        raise RuntimeError(f"Expected 100 extraction attempts, got {len(records)}.")
    frame, feature_columns, feature_validation = _build_feature_frame(
        records, dict(cfg["features"])
    )

    attempted_ids = [int(record["track_id"]) for record in records]
    genre_distribution = dict(
        sorted(Counter(str(row.genre_top) for row in pilot.itertuples(index=False)).items())
    )
    success_count = sum(record["extraction_status"] == "success" for record in records)
    failure_count = PILOT_TRACK_COUNT - success_count
    validation = {
        "attempted_exactly_100": len(records) == PILOT_TRACK_COUNT,
        "no_duplicate_track_ids": len(set(attempted_ids)) == PILOT_TRACK_COUNT,
        "all_eight_genres_represented": set(genre_distribution) == EXPECTED_GENRES,
        "balanced_genre_allocation": max(genre_distribution.values())
        - min(genre_distribution.values())
        <= 1,
        "seed_42_selection_reproducible": reproducible,
        "all_audio_paths_present": not missing_audio,
        **feature_validation,
    }

    processed_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_path, index=False)
    total_runtime = time.perf_counter() - run_started
    failed_tracks = [
        {
            "track_id": int(record["track_id"]),
            "genre_top": str(record["genre_top"]),
            "error_message": str(record["error_message"]),
        }
        for record in records
        if record["extraction_status"] == "failed"
    ]
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pilot_size": PILOT_TRACK_COUNT,
        "seed": PILOT_SEED,
        "eligible_source_tracks": len(eligible),
        "attempted_track_ids": attempted_ids,
        "total_attempted": len(records),
        "total_success": success_count,
        "total_failed": failure_count,
        "failed_tracks": failed_tracks,
        "genre_distribution": genre_distribution,
        "selection_sha256": hashlib.sha256(
            ",".join(map(str, attempted_ids)).encode("ascii")
        ).hexdigest(),
        "feature_count": len(feature_columns),
        "feature_columns": feature_columns,
        "sample_rate_hz": int(cfg["audio"]["sample_rate"]),
        "n_fft": int(cfg["features"]["n_fft"]),
        "hop_length": int(cfg["features"]["hop_length"]),
        "preprocessing": {
            "decoder": "Librosa loader with project-local FFmpeg available on PATH",
            "channels": "mono",
            "sample_rate_hz": int(cfg["audio"]["sample_rate"]),
            "resampling": "Librosa load-time resampling to configured sample rate",
            "max_duration_seconds": float(cfg["audio"]["clip_duration_sec"]),
            "min_duration_seconds": float(cfg["audio"].get("min_valid_duration_sec", 1.0)),
            "normalization": str(cfg["audio"].get("normalization", "peak")),
            "segmentation_mode": str(cfg["audio"].get("segmentation_mode", "whole_track")),
            "original_audio_modified": False,
        },
        "validation": validation,
        "validation_errors": [
            f"Missing audio paths: {missing_audio}" if missing_audio else "",
            *feature_validation["validation_errors"],
        ],
        "extraction_runtime_sec": round(extraction_elapsed, 3),
        "total_runtime_sec": round(total_runtime, 3),
        "average_sec_per_track": round(extraction_elapsed / PILOT_TRACK_COUNT, 4),
        "workers": 1,
        "feature_csv": str(output_path.relative_to(root)),
        "report": str(report_path.relative_to(root)),
        "log": str(log_path.relative_to(root)),
    }
    manifest["validation_errors"] = [error for error in manifest["validation_errors"] if error]
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _write_report(report_path, manifest, frame, feature_columns)
    logger.info(
        "Pilot complete: attempted=%d success=%d failed=%d features=%d runtime=%.2fs avg=%.4fs/track",
        len(records),
        success_count,
        failure_count,
        len(feature_columns),
        total_runtime,
        extraction_elapsed / PILOT_TRACK_COUNT,
    )
    logger.info("Saved pilot CSV=%s manifest=%s report=%s", output_path, manifest_path, report_path)
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
