"""Sequential, resumable feature extraction for the verified FMA selection."""

from __future__ import annotations

import hashlib
import json
import logging
import math
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import pandas as pd

from artistpulse.data.audio_verify import get_fma_track_path, resolve_fma_audio_root
from artistpulse.features.feature_aggregation import extract_track_features
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

EXPECTED_TRACKS = 2997
INVALID_TRACK_IDS = frozenset({99134, 108925, 133297})
BATCH_SIZE = 25
METADATA_COLUMNS = ("track_id", "genre_top", "extraction_status", "error_message")
CHECKPOINT_COLUMNS = (*METADATA_COLUMNS, "attempt_count")


def pending_track_ids(
    track_ids: list[int],
    latest_records: dict[int, dict[str, Any]],
) -> list[int]:
    """Return tracks without a successful checkpoint; failures remain retryable."""
    return [
        int(track_id)
        for track_id in track_ids
        if latest_records.get(int(track_id), {}).get("extraction_status") != "success"
    ]


def merge_checkpoint_records(
    existing: list[dict[str, Any]],
    updates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Upsert one batch by track ID while rejecting duplicate checkpoint rows."""
    merged: dict[int, dict[str, Any]] = {}
    for record in existing:
        track_id = int(record["track_id"])
        if track_id in merged:
            raise ValueError(f"Checkpoint contains duplicate track_id={track_id}.")
        merged[track_id] = record
    update_ids: set[int] = set()
    for record in updates:
        track_id = int(record["track_id"])
        if track_id in update_ids:
            raise ValueError(f"Batch contains duplicate track_id={track_id}.")
        update_ids.add(track_id)
        merged[track_id] = record
    return [merged[track_id] for track_id in sorted(merged)]


def _validate_feature_record(
    record: dict[str, Any],
    feature_columns: list[str],
) -> dict[str, Any]:
    """Keep only complete finite successes; convert malformed results to explicit failures."""
    status = record.get("extraction_status")
    error = str(record.get("error_message") or "")
    if status != "success":
        return {
            "track_id": int(record["track_id"]),
            "genre_top": str(record["genre_top"]),
            "extraction_status": "failed",
            "error_message": error or "Extractor returned no successful result.",
        }

    missing = [column for column in feature_columns if column not in record]
    invalid = []
    for column in feature_columns:
        if column not in record:
            continue
        try:
            if not math.isfinite(float(record[column])):
                invalid.append(column)
        except (TypeError, ValueError):
            invalid.append(column)
    if missing or invalid:
        reasons = []
        if missing:
            reasons.append(f"missing feature values: {missing}")
        if invalid:
            reasons.append(f"non-finite feature values: {invalid}")
        return {
            "track_id": int(record["track_id"]),
            "genre_top": str(record["genre_top"]),
            "extraction_status": "failed",
            "error_message": "; ".join(reasons),
        }

    return {
        "track_id": int(record["track_id"]),
        "genre_top": str(record["genre_top"]),
        "extraction_status": "success",
        "error_message": error,
        **{column: float(record[column]) for column in feature_columns},
    }


def _read_attempt_journal(
    journal_path: Path,
    expected_genres: dict[int, str],
    feature_columns: list[str],
) -> tuple[dict[int, dict[str, Any]], Counter[int]]:
    latest: dict[int, dict[str, Any]] = {}
    attempt_counts: Counter[int] = Counter()
    if not journal_path.is_file():
        return latest, attempt_counts

    with journal_path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                raise ValueError(f"Blank attempt-journal line at {journal_path}:{line_number}.")
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid attempt-journal JSON at {journal_path}:{line_number}: {exc}"
                ) from exc
            track_id = int(record["track_id"])
            if track_id not in expected_genres:
                raise ValueError(f"Attempt journal contains out-of-selection track {track_id}.")
            if str(record["genre_top"]) != expected_genres[track_id]:
                raise ValueError(f"Attempt journal genre mismatch for track {track_id}.")
            if record.get("extraction_status") not in {"success", "failed"}:
                raise ValueError(f"Attempt journal has invalid status for track {track_id}.")
            attempt_number = int(record.get("attempt_count", 0))
            if attempt_number <= attempt_counts[track_id]:
                raise ValueError(f"Attempt counter is not increasing for track {track_id}.")
            original_status = record.get("extraction_status")
            normalized = _validate_feature_record(record, feature_columns)
            if original_status == "success" and normalized["extraction_status"] != "success":
                raise ValueError(f"Attempt journal has invalid successful row for {track_id}.")
            normalized["attempt_count"] = attempt_number
            attempt_counts[track_id] = attempt_number
            latest[track_id] = normalized
    return latest, attempt_counts


def _read_checkpoint(
    checkpoint_path: Path,
    expected_genres: dict[int, str],
    feature_columns: list[str],
) -> dict[int, dict[str, Any]]:
    if not checkpoint_path.is_file():
        return {}
    checkpoint = pd.read_csv(checkpoint_path)
    required = set(CHECKPOINT_COLUMNS) | set(feature_columns)
    missing_columns = required - set(checkpoint.columns)
    if missing_columns:
        raise ValueError(f"Checkpoint is missing columns: {sorted(missing_columns)}")
    if checkpoint["track_id"].duplicated().any():
        raise ValueError("Checkpoint contains duplicate track IDs.")
    records: dict[int, dict[str, Any]] = {}
    for row in checkpoint.to_dict("records"):
        track_id = int(row["track_id"])
        if track_id not in expected_genres:
            raise ValueError(f"Checkpoint contains out-of-selection track {track_id}.")
        if str(row["genre_top"]) != expected_genres[track_id]:
            raise ValueError(f"Checkpoint genre mismatch for track {track_id}.")
        if row.get("extraction_status") not in {"success", "failed"}:
            raise ValueError(f"Checkpoint has invalid status for track {track_id}.")
        original_status = row.get("extraction_status")
        record = _validate_feature_record(row, feature_columns)
        if original_status == "success" and record["extraction_status"] != "success":
            raise ValueError(f"Checkpoint has invalid successful row for {track_id}.")
        record["attempt_count"] = int(row["attempt_count"])
        records[track_id] = record
    return records


def _write_frame(path: Path, frame: pd.DataFrame) -> None:
    """Write a deterministic CSV, preserving a matching completed file unchanged."""
    content = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    if path.exists():
        if path.read_text(encoding="utf-8") != content:
            raise FileExistsError(f"Refusing to overwrite a different completed output: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="")


def _write_json_if_missing(path: Path, payload: dict[str, Any]) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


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


def _preflight(
    root: Path,
    manifests_dir: Path,
    feature_columns: list[str],
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame], Path, dict[str, Any]]:
    selection_path = manifests_dir / "fma_selected_3000.csv"
    integrity_path = manifests_dir / "fma_audio_integrity.csv"
    selection = pd.read_csv(selection_path)
    integrity = pd.read_csv(integrity_path)
    if len(selection) != EXPECTED_TRACKS or selection["track_id"].duplicated().any():
        raise ValueError(f"Expected {EXPECTED_TRACKS} unique selected tracks.")
    if not {"track_id", "genre_top"}.issubset(selection.columns):
        raise ValueError("Selection manifest is missing track_id or genre_top.")
    if not {
        "track_id",
        "status",
        "crc32_valid",
        "file_exists",
        "ffmpeg_readable",
    }.issubset(integrity.columns):
        raise ValueError("Audio integrity manifest has an unexpected schema.")

    selected_ids = set(selection["track_id"].astype(int))
    if selected_ids & INVALID_TRACK_IDS:
        raise ValueError(f"Invalid source IDs remain selected: {sorted(selected_ids & INVALID_TRACK_IDS)}")
    valid_integrity = integrity.loc[integrity["track_id"].astype(int).isin(selected_ids)]
    valid_ids = set(
        valid_integrity.loc[valid_integrity["status"] == "valid", "track_id"].astype(int)
    )
    if valid_ids != selected_ids or len(valid_integrity) != EXPECTED_TRACKS:
        raise ValueError("Selection and integrity manifest do not agree on the 2,997 valid tracks.")
    if not valid_integrity["crc32_valid"].astype(str).str.lower().eq("true").all():
        raise ValueError("A selected track does not have a verified ZIP CRC-32.")
    if not valid_integrity["file_exists"].astype(str).str.lower().eq("true").all():
        raise ValueError("Integrity manifest reports a missing selected audio file.")

    selection["track_id"] = selection["track_id"].astype(int)
    selection = selection.sort_values("track_id", kind="mergesort").reset_index(drop=True)
    integrity_by_id = valid_integrity.set_index(valid_integrity["track_id"].astype(int))
    audio_root = None
    configured_extract_dir = root / "data" / "raw" / "fma" / "fma_small"
    for candidate in (
        root / "data" / "raw" / "fma_small",
        resolve_fma_audio_root(configured_extract_dir),
    ):
        if get_fma_track_path(candidate, int(selection.iloc[0]["track_id"])).is_file():
            audio_root = candidate
            break
    if audio_root is None:
        raise FileNotFoundError("Could not resolve the local FMA Small audio directory.")

    missing_audio = [
        int(track_id)
        for track_id in selection["track_id"]
        if not get_fma_track_path(audio_root, int(track_id)).is_file()
    ]
    if missing_audio:
        raise FileNotFoundError(f"Selected audio files are missing: {missing_audio[:20]}")

    split_frames: dict[str, pd.DataFrame] = {}
    for split_name in ("train", "val", "test"):
        split_path = manifests_dir / f"fma_{split_name}.csv"
        split = pd.read_csv(split_path)
        if not {"track_id", "genre_top", "artist_id"}.issubset(split.columns):
            raise ValueError(f"Split manifest {split_path.name} has an unexpected schema.")
        if split["track_id"].duplicated().any():
            raise ValueError(f"Split {split_name} contains duplicate track IDs.")
        if set(split["track_id"].astype(int)) & INVALID_TRACK_IDS:
            raise ValueError(f"Invalid source IDs are present in split {split_name}.")
        split_frames[split_name] = split.sort_values("track_id", kind="mergesort").reset_index(drop=True)

    split_ids = {
        name: set(frame["track_id"].astype(int))
        for name, frame in split_frames.items()
    }
    if set.union(*split_ids.values()) != selected_ids:
        raise ValueError("Train/validation/test manifests do not partition the selected tracks.")
    expected_split_counts = {"train": 2139, "val": 429, "test": 429}
    actual_split_counts = {name: len(frame) for name, frame in split_frames.items()}
    if actual_split_counts != expected_split_counts:
        raise ValueError(
            f"Split sizes differ from the approved assignments: {actual_split_counts}"
        )
    for left, right in (("train", "val"), ("train", "test"), ("val", "test")):
        if split_ids[left] & split_ids[right]:
            raise ValueError(f"Track IDs overlap between {left} and {right}.")

    artist_sets = {
        name: set(frame["artist_id"].dropna().astype(int))
        for name, frame in split_frames.items()
    }
    overlap_counts = {
        f"{left}_{right}": len(artist_sets[left] & artist_sets[right])
        for left, right in (("train", "val"), ("train", "test"), ("val", "test"))
    }
    if any(overlap_counts.values()):
        raise ValueError(f"Artist overlap found across splits: {overlap_counts}")

    genre_lookup = dict(zip(selection["track_id"], selection["genre_top"].astype(str)))
    for split_name, split in split_frames.items():
        for row in split.itertuples(index=False):
            if genre_lookup[int(row.track_id)] != str(row.genre_top):
                raise ValueError(f"Genre mismatch for track {row.track_id} in {split_name}.")

    if len(feature_columns) != 75 or len(set(feature_columns)) != 75:
        raise ValueError("Pilot manifest must provide exactly 75 unique feature columns.")
    checks = {
        "selected_tracks": len(selection),
        "selected_ids_unique": len(selected_ids),
        "valid_integrity_tracks": len(valid_ids),
        "missing_audio_files": 0,
        "excluded_invalid_ids_absent": True,
        "split_counts": actual_split_counts,
        "split_track_overlap_counts": {"train_val": 0, "train_test": 0, "val_test": 0},
        "artist_overlap_counts": overlap_counts,
        "split_union_matches_selection": True,
    }
    return selection, split_frames, audio_root, checks


def _tempo_analysis(
    frame: pd.DataFrame,
    sample_rate: int,
    hop_length: int,
) -> dict[str, Any]:
    tempos = pd.to_numeric(
        frame.loc[frame["extraction_status"] == "success", "tempo_bpm"],
        errors="raise",
    ).dropna()
    if tempos.empty:
        return {"available": False, "reason": "No successful tempo values were extracted."}

    counts = tempos.value_counts().sort_values(ascending=False)
    edges = [0, 60, 90, 120, 150, 180, 210, float("inf")]
    labels = ["<60", "60-<90", "90-<120", "120-<150", "150-<180", "180-<210", ">=210"]
    histogram = np.histogram(tempos.to_numpy(dtype=float), bins=edges)[0]
    lag_values = 60.0 * sample_rate / (hop_length * tempos.to_numpy(dtype=float))
    max_lag_deviation = float(np.max(np.abs(lag_values - np.rint(lag_values))))
    return {
        "available": True,
        "successful_track_count": int(len(tempos)),
        "unique_bpm_values": int(tempos.nunique()),
        "minimum_bpm": float(tempos.min()),
        "q1_bpm": float(tempos.quantile(0.25)),
        "median_bpm": float(tempos.median()),
        "mean_bpm": float(tempos.mean()),
        "q3_bpm": float(tempos.quantile(0.75)),
        "maximum_bpm": float(tempos.max()),
        "distribution_histogram": {
            label: int(count) for label, count in zip(labels, histogram)
        },
        "most_common_bpm_values": [
            {"bpm": float(bpm), "count": int(count)}
            for bpm, count in counts.head(10).items()
        ],
        "tempo_bin_resolution": (
            "Integer tempogram lag bins; BPM = 60 * sample_rate / (hop_length * lag_frames)."
        ),
        "integer_lag_bin_max_deviation": max_lag_deviation,
        "estimator": {
            "library": "librosa.feature.tempo",
            "librosa_version": librosa.__version__,
            "aggregation": "mean over the global tempogram",
            "autocorrelation_window_seconds": 8.0,
            "default_prior": "log-normal-shaped prior around start_bpm=120 (std_bpm=1 in log2 space)",
            "max_tempo_bpm": 320.0,
            "fallback_used": False,
        },
        "interpretation": (
            "Repeated values arise from selecting among discrete integer tempogram lags, "
            "with the default prior favoring tempos near 120 BPM; this implementation has "
            "no fallback tempo. These are signal-derived estimates, not unquantized BPM "
            "measurements, and a single global estimate cannot resolve all half/double-tempo ambiguities."
        ),
    }


def _write_integrity_report(
    path: Path,
    manifest: dict[str, Any],
    full_frame: pd.DataFrame,
) -> None:
    tempo = manifest["tempo_analysis"]
    lines = [
        "# Full FMA Feature Extraction Integrity Report",
        "",
        f"- Generated (UTC): {manifest['generated_at_utc']}",
        f"- Tracks in active selection: {manifest['total_tracks']}",
        f"- Successful: {manifest['total_success']} | failed: {manifest['total_failed']}",
        f"- Feature dimensions: {manifest['feature_count']} per track",
        f"- Runtime: {manifest['total_runtime_sec']:.2f} s total; "
        f"{manifest['average_sec_per_track']:.3f} s per attempted track",
        "- Processing: sequential (one worker); local audio only; no source files modified.",
        "",
        "## Preflight and split integrity",
        "",
        f"- Missing selected audio files: {manifest['preflight']['missing_audio_files']}",
        f"- Invalid IDs excluded: {', '.join(map(str, sorted(INVALID_TRACK_IDS)))}",
        f"- Train/validation/test counts: {manifest['split_counts']}",
        f"- Artist overlap counts: {manifest['preflight']['artist_overlap_counts']}",
        f"- Split feature rows match metadata IDs and genres: {manifest['split_metadata_match']}",
        "",
        "## Feature validity",
        "",
        "- Feature definitions and preprocessing match the verified 100-track pilot.",
        "- Feature set: MFCC, chroma, spectral centroid/bandwidth/rolloff/contrast, RMS, ZCR, and tempo.",
        f"- Unique track IDs: {manifest['unique_track_ids']}",
        f"- Successful rows complete and finite: {manifest['successful_features_complete_and_finite']}",
        f"- Successful rows with missing feature values: {manifest['successful_rows_with_missing_features']}",
        f"- Successful rows with infinite feature values: {manifest['successful_rows_with_infinite_features']}",
        f"- Failed IDs: {', '.join(map(str, manifest['failed_track_ids'])) or 'None'}",
        "",
        "## Genre distribution",
        "",
        "| Genre | Tracks |",
        "|:--|--:|",
    ]
    for genre, count in manifest["genre_distribution"].items():
        lines.append(f"| {genre} | {count} |")
    lines.extend(["", "## Tempo investigation", ""])
    if tempo.get("available"):
        lines.extend(
            [
                f"- Librosa version: {tempo['estimator']['librosa_version']}.",
                f"- Unique BPM values: {tempo['unique_bpm_values']} of {tempo['successful_track_count']} successful tracks.",
                f"- Range: {tempo['minimum_bpm']:.3f}–{tempo['maximum_bpm']:.3f}; "
                f"median {tempo['median_bpm']:.3f}, mean {tempo['mean_bpm']:.3f} BPM.",
                f"- Estimator: mean-aggregated 8-second tempogram, default prior centered at 120 BPM; no fallback.",
                f"- BPM grid: `{tempo['tempo_bin_resolution']}`",
                f"- Integer-lag mapping maximum deviation: {tempo['integer_lag_bin_max_deviation']:.3g} lag frames.",
                f"- Interpretation: {tempo['interpretation']}",
                "",
                "| BPM range | Tracks |",
                "|:--|--:|",
            ]
        )
        for label, count in tempo["distribution_histogram"].items():
            lines.append(f"| {label} | {count} |")
        lines.extend(["", "Most common values:", ""])
        for item in tempo["most_common_bpm_values"]:
            lines.append(f"- {item['bpm']:.6f} BPM: {item['count']} tracks")
    else:
        lines.append(tempo["reason"])
    lines.extend(["", "No model training or Week 3 processing was performed.", ""])
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    run_started = time.perf_counter()
    cfg = load_config()
    root = Path(cfg["_project_root"])
    manifests_dir = resolve_path(cfg, "manifests_dir")
    processed_dir = resolve_path(cfg, "processed_dir")
    reports_dir = resolve_path(cfg, "week2_reports_dir")
    logs_dir = resolve_path(cfg, "logs_dir")

    pilot_manifest_path = processed_dir / "fma_pilot_100_manifest.json"
    if not pilot_manifest_path.is_file():
        raise FileNotFoundError(f"Pilot manifest not found: {pilot_manifest_path}")
    pilot_manifest = json.loads(pilot_manifest_path.read_text(encoding="utf-8"))
    feature_columns = list(pilot_manifest.get("feature_columns", []))
    if len(feature_columns) != 75 or pilot_manifest.get("total_success") != 100:
        raise ValueError("The verified 100-track pilot manifest is not usable.")
    if (
        int(cfg["audio"]["sample_rate"]) != pilot_manifest["sample_rate_hz"]
        or bool(cfg["audio"]["mono"]) != (
            pilot_manifest["preprocessing"]["channels"] == "mono"
        )
        or str(cfg["audio"].get("normalization", "peak"))
        != pilot_manifest["preprocessing"]["normalization"]
        or int(cfg["features"]["n_fft"]) != pilot_manifest["n_fft"]
        or int(cfg["features"]["hop_length"]) != pilot_manifest["hop_length"]
        or int(cfg["features"]["n_mfcc"]) != 13
        or int(cfg["features"]["n_chroma"]) != 12
    ):
        raise ValueError("Current preprocessing/features config differs from the verified pilot.")

    selection, split_frames, audio_root, preflight = _preflight(
        root, manifests_dir, feature_columns
    )
    expected_genres = {
        int(row.track_id): str(row.genre_top)
        for row in selection.itertuples(index=False)
    }
    track_ids = selection["track_id"].astype(int).tolist()
    integrity = pd.read_csv(manifests_dir / "fma_audio_integrity.csv")
    integrity_by_id = integrity.set_index(integrity["track_id"].astype(int))
    if not integrity_by_id.loc[track_ids, "ffmpeg_readable"].astype(str).str.lower().eq("true").all():
        raise ValueError("A selected track is not FFmpeg-readable in the integrity manifest.")

    configured_csv = Path(cfg["features"]["output_csv"])
    output_path = configured_csv if configured_csv.is_absolute() else root / configured_csv
    split_output_paths = {
        name: processed_dir / f"fma_{name}_features.csv"
        for name in ("train", "val", "test")
    }
    checkpoint_path = processed_dir / "fma_features_checkpoint.csv"
    journal_path = processed_dir / "fma_feature_attempts.jsonl"
    manifest_path = processed_dir / "fma_feature_extraction_manifest.json"
    report_path = reports_dir / "fma_full_feature_integrity_report.md"
    log_path = logs_dir / "fma_full_feature_extraction.log"
    logger = setup_logging(
        "artistpulse.feature_extraction_full",
        cfg["logging"]["level"],
        log_path,
    )
    logger.info(
        "Preflight passed: %d valid tracks, all audio present, split/artist checks passed.",
        len(selection),
    )

    latest_records: dict[int, dict[str, Any]] = {}
    attempt_counts: Counter[int] = Counter()
    final_output_exists = output_path.is_file()
    if final_output_exists:
        completed = pd.read_csv(output_path)
        required = set(METADATA_COLUMNS) | set(feature_columns)
        if (
            set(completed.columns) != required
            or completed["track_id"].duplicated().any()
        ):
            raise ValueError(f"Existing full dataset is incomplete or malformed: {output_path}")
        if set(completed["track_id"].astype(int)) != set(track_ids):
            raise ValueError("Existing full dataset does not cover the verified selection.")
        journal_records, journal_attempt_counts = _read_attempt_journal(
            journal_path, expected_genres, feature_columns
        )
        for row in completed.to_dict("records"):
            track_id = int(row["track_id"])
            if track_id not in expected_genres:
                raise ValueError(f"Existing full dataset contains unexpected track {track_id}.")
            if str(row["genre_top"]) != expected_genres[track_id]:
                raise ValueError(f"Existing full dataset genre mismatch for track {track_id}.")
            if row["extraction_status"] not in {"success", "failed"}:
                raise ValueError(f"Existing full dataset has invalid status for {track_id}.")
            record = _validate_feature_record(row, feature_columns)
            if row["extraction_status"] == "success" and record["extraction_status"] != "success":
                raise ValueError(f"Existing full dataset has invalid features for {track_id}.")
            record["attempt_count"] = journal_attempt_counts.get(track_id, 1)
            latest_records[track_id] = record
            attempt_counts[track_id] = record["attempt_count"]
            if track_id in journal_records and (
                journal_records[track_id]["extraction_status"]
                != record["extraction_status"]
            ):
                raise ValueError(f"Attempt journal and completed output disagree for {track_id}.")
        if len(latest_records) != EXPECTED_TRACKS:
            raise ValueError("Existing full dataset has an incorrect track count.")
        logger.info("Using existing complete feature dataset without re-extraction.")
    else:
        latest_records, attempt_counts = _read_attempt_journal(
            journal_path, expected_genres, feature_columns
        )
        checkpoint_records = _read_checkpoint(
            checkpoint_path, expected_genres, feature_columns
        )
        for track_id, record in checkpoint_records.items():
            if track_id not in latest_records:
                latest_records[track_id] = record
                attempt_counts[track_id] = int(record["attempt_count"])
            elif int(record["attempt_count"]) > attempt_counts[track_id]:
                raise ValueError(
                    f"Checkpoint is newer than the attempt journal for track {track_id}."
                )

    pending = (
        []
        if final_output_exists
        else pending_track_ids(track_ids, latest_records)
    )
    successful_already_complete = sum(
        record["extraction_status"] == "success"
        for record in latest_records.values()
    )
    initial_successful_ids = {
        track_id
        for track_id, record in latest_records.items()
        if record["extraction_status"] == "success"
    }
    logger.info(
        "Resume state: %d successful tracks already complete; %d tracks pending or retryable.",
        successful_already_complete,
        len(pending),
    )
    run_attempt_count = 0
    extraction_started = time.perf_counter()
    pending_rows = selection.set_index("track_id").loc[pending].reset_index()
    for batch_start in range(0, len(pending_rows), BATCH_SIZE):
        batch = pending_rows.iloc[batch_start : batch_start + BATCH_SIZE]
        batch_records: list[dict[str, Any]] = []
        with journal_path.open("a", encoding="utf-8", newline="\n") as journal:
            for row in batch.to_dict("records"):
                track_id = int(row["track_id"])
                genre = str(row["genre_top"])
                path = get_fma_track_path(audio_root, track_id)
                try:
                    extracted = extract_track_features(
                        track_id=track_id,
                        file_path=path,
                        genre_top=genre,
                        audio_cfg=dict(cfg["audio"]),
                        features_cfg=dict(cfg["features"]),
                    )
                except Exception as exc:
                    extracted = {
                        "track_id": track_id,
                        "genre_top": genre,
                        "extraction_status": "failed",
                        "error_message": f"{type(exc).__name__}: {exc}",
                    }
                normalized = _validate_feature_record(extracted, feature_columns)
                attempt_count = attempt_counts[track_id] + 1
                normalized["attempt_count"] = attempt_count
                event = {
                    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
                    **normalized,
                }
                journal.write(json.dumps(event, ensure_ascii=False, allow_nan=False) + "\n")
                journal.flush()
                attempt_counts[track_id] = attempt_count
                latest_records[track_id] = normalized
                batch_records.append(normalized)
                run_attempt_count += 1
                if normalized["extraction_status"] == "failed":
                    logger.error(
                        "Extraction failed: track_id=%d attempt=%d error=%s",
                        track_id,
                        attempt_count,
                        normalized["error_message"],
                    )

        checkpoint_records = merge_checkpoint_records(
            list(latest_records.values()), batch_records
        )
        checkpoint_frame = pd.DataFrame(
            checkpoint_records,
            columns=[*CHECKPOINT_COLUMNS, *feature_columns],
        ).sort_values("track_id", kind="mergesort")
        checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        checkpoint_tmp = checkpoint_path.with_name(
            checkpoint_path.name + ".tmp"
        )
        checkpoint_frame.to_csv(
            checkpoint_tmp,
            index=False,
            float_format="%.10g",
            lineterminator="\n",
        )
        checkpoint_tmp.replace(checkpoint_path)
        success_so_far = sum(
            record["extraction_status"] == "success"
            for record in latest_records.values()
        )
        failed_so_far = len(latest_records) - success_so_far
        logger.info(
            "Progress: %d/%d attempts this run; checkpoint covers %d/%d tracks "
            "(%d successful, %d failed).",
            run_attempt_count,
            len(pending),
            len(latest_records),
            EXPECTED_TRACKS,
            success_so_far,
            failed_so_far,
        )

    if set(latest_records) != set(track_ids):
        missing_ids = sorted(set(track_ids) - set(latest_records))
        raise RuntimeError(f"Extraction/checkpoint state is missing tracks: {missing_ids[:20]}")

    all_records = [latest_records[track_id] for track_id in track_ids]
    full_frame = pd.DataFrame(
        [
            {
                **{column: record.get(column, "") for column in METADATA_COLUMNS},
                **{column: record.get(column, np.nan) for column in feature_columns},
            }
            for record in all_records
        ],
        columns=[*METADATA_COLUMNS, *feature_columns],
    )
    if len(full_frame) != EXPECTED_TRACKS or full_frame["track_id"].duplicated().any():
        raise RuntimeError("Completed dataset has an unexpected row count or duplicate IDs.")

    success_mask = full_frame["extraction_status"] == "success"
    successful_features = full_frame.loc[success_mask, feature_columns]
    missing_success_values = int(successful_features.isna().sum().sum())
    infinite_success_values = int(
        np.isinf(successful_features.to_numpy(dtype=np.float64)).sum()
    )
    successful_complete_finite = missing_success_values == 0 and infinite_success_values == 0
    if not successful_complete_finite:
        raise RuntimeError(
            "Successful feature rows contain missing or infinite values; checkpoint preserved."
        )

    feature_genres = dict(
        sorted(Counter(full_frame["genre_top"].astype(str)).items())
    )
    split_feature_frames: dict[str, pd.DataFrame] = {}
    split_metadata_match: dict[str, bool] = {}
    for split_name, metadata in split_frames.items():
        ids = set(metadata["track_id"].astype(int))
        split_features = (
            full_frame.loc[full_frame["track_id"].astype(int).isin(ids)]
            .sort_values("track_id", kind="mergesort")
            .reset_index(drop=True)
        )
        source_genres = dict(
            zip(metadata["track_id"].astype(int), metadata["genre_top"].astype(str))
        )
        match = (
            set(split_features["track_id"].astype(int)) == ids
            and len(split_features) == len(metadata)
            and all(
                source_genres[int(row.track_id)] == str(row.genre_top)
                for row in split_features.itertuples(index=False)
            )
        )
        split_metadata_match[split_name] = match
        if not match:
            raise RuntimeError(f"Feature rows do not match {split_name} metadata.")
        split_feature_frames[split_name] = split_features

    extraction_elapsed = time.perf_counter() - extraction_started
    total_runtime = time.perf_counter() - run_started
    success_count = int(success_mask.sum())
    failed_records = [
        {
            "track_id": int(record["track_id"]),
            "genre_top": str(record["genre_top"]),
            "attempts": int(record["attempt_count"]),
            "error_message": str(record["error_message"]),
        }
        for record in all_records
        if record["extraction_status"] == "failed"
    ]
    split_counts = {name: len(frame) for name, frame in split_feature_frames.items()}
    tempo_analysis = _tempo_analysis(
        full_frame,
        sample_rate=int(cfg["audio"]["sample_rate"]),
        hop_length=int(cfg["features"]["hop_length"]),
    )
    selection_fingerprint = hashlib.sha256(
        "\n".join(
            f"{int(row.track_id)},{row.genre_top}"
            for row in selection.itertuples(index=False)
        ).encode("utf-8")
    ).hexdigest()
    validation = {
        "attempted_track_count_matches": len(full_frame) == EXPECTED_TRACKS,
        "success_plus_failure_matches_total": success_count + len(failed_records)
        == EXPECTED_TRACKS,
        "unique_track_ids": full_frame["track_id"].nunique() == EXPECTED_TRACKS,
        "feature_count_is_75": len(feature_columns) == 75,
        "successful_rows_have_no_missing_or_infinite_features": successful_complete_finite,
        "all_split_feature_ids_and_genres_match_metadata": all(split_metadata_match.values()),
        "artist_overlap_is_zero": not any(preflight["artist_overlap_counts"].values()),
        "invalid_source_ids_excluded": not (
            set(full_frame["track_id"].astype(int)) & INVALID_TRACK_IDS
        ),
        "selection_order_is_deterministic": track_ids == sorted(track_ids),
        "resume_skips_successes": not (initial_successful_ids & set(pending)),
    }
    if not all(validation.values()):
        raise RuntimeError(f"Full extraction validation failed: {validation}")

    output_paths = {
        "full": output_path,
        **split_output_paths,
    }
    _write_frame(output_path, full_frame)
    for split_name, split_frame in split_feature_frames.items():
        _write_frame(split_output_paths[split_name], split_frame)

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "completed" if not failed_records else "completed_with_failures",
        "total_tracks": EXPECTED_TRACKS,
        "total_attempted_this_run": run_attempt_count,
        "total_success": success_count,
        "total_failed": len(failed_records),
        "unique_track_ids": int(full_frame["track_id"].nunique()),
        "selection_sha256": selection_fingerprint,
        "invalid_track_ids_excluded": sorted(INVALID_TRACK_IDS),
        "genre_distribution": feature_genres,
        "feature_count": len(feature_columns),
        "feature_columns": feature_columns,
        "feature_definition_source": "Same extract_track_features implementation and config used by the verified 100-track pilot.",
        "sample_rate_hz": int(cfg["audio"]["sample_rate"]),
        "mono": bool(cfg["audio"]["mono"]),
        "normalization": str(cfg["audio"].get("normalization", "peak")),
        "max_duration_seconds": float(cfg["audio"]["clip_duration_sec"]),
        "min_duration_seconds": float(cfg["audio"].get("min_valid_duration_sec", 1.0)),
        "segmentation_mode": str(cfg["audio"].get("segmentation_mode", "whole_track")),
        "n_mfcc": int(cfg["features"]["n_mfcc"]),
        "n_chroma": int(cfg["features"]["n_chroma"]),
        "n_fft": int(cfg["features"]["n_fft"]),
        "hop_length": int(cfg["features"]["hop_length"]),
        "preflight": preflight,
        "split_counts": split_counts,
        "split_metadata_match": split_metadata_match,
        "validation": validation,
        "successful_features_complete_and_finite": successful_complete_finite,
        "successful_rows_with_missing_features": missing_success_values,
        "successful_rows_with_infinite_features": infinite_success_values,
        "failed_track_ids": [record["track_id"] for record in failed_records],
        "failed_tracks": failed_records,
        "attempt_counts": {
            "total_attempt_events": int(sum(attempt_counts.values())),
            "retry_events": int(sum(max(0, count - 1) for count in attempt_counts.values())),
            "maximum_per_track": int(max(attempt_counts.values(), default=0)),
        },
        "resume": {
            "checkpoint_file": str(checkpoint_path.relative_to(root)),
            "attempt_journal": str(journal_path.relative_to(root)),
            "successful_tracks_skipped": successful_already_complete,
            "pending_at_start": len(pending),
            "resume_is_idempotent_for_successes": validation["resume_skips_successes"],
        },
        "tempo_analysis": tempo_analysis,
        "extraction_runtime_sec": round(extraction_elapsed, 3),
        "total_runtime_sec": round(total_runtime, 3),
        "average_sec_per_track": round(
            extraction_elapsed / max(run_attempt_count, 1), 4
        ),
        "average_total_runtime_per_dataset_track": round(
            total_runtime / EXPECTED_TRACKS, 4
        ),
        "workers": 1,
        "outputs": {
            key: str(path.relative_to(root))
            for key, path in output_paths.items()
        },
        "integrity_report": str(report_path.relative_to(root)),
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    _write_json_if_missing(manifest_path, manifest)
    reports_dir.mkdir(parents=True, exist_ok=True)
    if not report_path.exists():
        _write_integrity_report(report_path, manifest, full_frame)

    logger.info(
        "Full extraction complete: tracks=%d success=%d failed=%d features=%d runtime=%.2fs",
        EXPECTED_TRACKS,
        success_count,
        len(failed_records),
        len(feature_columns),
        total_runtime,
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
