"""Week 2 CLI: Remote selective ZIP extraction + CRC-32 & FFmpeg verification.

Supports:
  --limit N       Proof-of-concept mode (extract & verify first N selected tracks)
  --workers W     Controlled HTTP concurrency (default: 4)
  --max-gap B     Max byte gap to merge nearby Range requests (default: 65536)

Never downloads the complete 7.68 GB archive.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
import zlib
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from joblib import Parallel, delayed

from artistpulse.data.remote_zip import (
    RemoteZipEntry,
    extract_remote_entries,
    fetch_remote_zip_index,
)
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.ffmpeg import configure_ffmpeg
from artistpulse.utils.logging_utils import setup_logging


def _track_id_from_entry_name(name: str) -> int:
    return int(Path(name).stem)


def _fma_local_path(dest_dir: Path, track_id: int) -> Path:
    tid_str = f"{int(track_id):06d}"
    return dest_dir / tid_str[:3] / f"{tid_str}.mp3"


def _verify_single_mp3(
    track_id: int,
    file_path: Path,
    expected_crc32: int,
    ffmpeg_exe: str,
    ffprobe_exe: str,
) -> dict:
    rec = {
        "track_id": int(track_id),
        "file_path": str(file_path),
        "file_exists": False,
        "file_size_bytes": 0,
        "crc32_expected": f"{expected_crc32:08x}",
        "crc32_actual": "",
        "crc32_valid": False,
        "duration_seconds": None,
        "sample_rate": None,
        "channels": None,
        "codec": None,
        "ffmpeg_readable": False,
        "status": "missing",
        "error_details": "",
    }
    if not file_path.is_file():
        rec["error_details"] = "file_missing"
        return rec

    rec["file_exists"] = True
    raw = file_path.read_bytes()
    rec["file_size_bytes"] = len(raw)
    if len(raw) == 0:
        rec["status"] = "zero_byte"
        rec["error_details"] = "zero_byte_file"
        return rec

    actual_crc = zlib.crc32(raw) & 0xFFFFFFFF
    rec["crc32_actual"] = f"{actual_crc:08x}"
    rec["crc32_valid"] = actual_crc == expected_crc32
    if not rec["crc32_valid"]:
        rec["status"] = "crc_mismatch"
        rec["error_details"] = f"crc_mismatch: expected {expected_crc32:08x}, got {actual_crc:08x}"
        return rec

    try:
        probe = subprocess.run(
            [
                ffprobe_exe, "-v", "error",
                "-select_streams", "a:0",
                "-show_entries", "stream=sample_rate,channels,duration,codec_name",
                "-of", "json", str(file_path),
            ],
            capture_output=True, text=True, timeout=30,
        )
        if probe.returncode != 0:
            rec["status"] = "unreadable"
            rec["error_details"] = f"ffprobe_error: {probe.stderr.strip()[:250]}"
            return rec
        streams = json.loads(probe.stdout or "{}").get("streams", [])
        if not streams:
            rec["status"] = "unreadable"
            rec["error_details"] = "no_audio_stream"
            return rec
        s = streams[0]
        rec["duration_seconds"] = float(s["duration"]) if s.get("duration") else None
        rec["sample_rate"] = int(s["sample_rate"]) if s.get("sample_rate") else None
        rec["channels"] = int(s["channels"]) if s.get("channels") else None
        rec["codec"] = s.get("codec_name")
    except Exception as exc:
        rec["status"] = "unreadable"
        rec["error_details"] = f"ffprobe_exception: {exc}"
        return rec

    try:
        dec = subprocess.run(
            [ffmpeg_exe, "-v", "error", "-i", str(file_path), "-f", "null", "-"],
            capture_output=True, text=True, timeout=60,
        )
        if dec.returncode != 0:
            rec["status"] = "corrupted"
            rec["error_details"] = f"ffmpeg_decode_error: {dec.stderr.strip()[:250]}"
            return rec
        if dec.stderr.strip():
            rec["error_details"] = f"ffmpeg_warning: {dec.stderr.strip()[:200]}"
    except Exception as exc:
        rec["status"] = "corrupted"
        rec["error_details"] = f"ffmpeg_exception: {exc}"
        return rec

    rec["ffmpeg_readable"] = True
    rec["status"] = "valid"
    return rec


def main() -> None:
    parser = argparse.ArgumentParser(description="Remote selective FMA ZIP extraction")
    parser.add_argument("--limit", type=int, default=None, help="Extract only first N tracks (for POC)")
    parser.add_argument("--workers", type=int, default=4, help="HTTP Range download workers (default: 4)")
    parser.add_argument("--max-gap", type=int, default=65536, help="Max gap in bytes to merge nearby ranges")
    args = parser.parse_args()

    cfg = load_config()
    root = Path(cfg["_project_root"])
    logger = setup_logging(
        "artistpulse.extract_remote_fma",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )

    url = cfg["datasets"]["fma"]["small_url"]
    manifests_dir = resolve_path(cfg, "manifests_dir")
    selection_csv = manifests_dir / "fma_selected_3000.csv"
    dest_dir = root / "data" / "raw" / "fma_small"
    dest_dir.mkdir(parents=True, exist_ok=True)

    sel_df = pd.read_csv(selection_csv)
    if args.limit is not None:
        sel_df = sel_df.head(args.limit).copy()
        logger.info("POC MODE: limited to first %d selected tracks.", len(sel_df))
    track_ids = sel_df["track_id"].astype(int).tolist()

    # 1. Inspect remote ZIP Central Directory (tail + CD only)
    t_start = time.perf_counter()
    logger.info("Fetching remote ZIP index from %s ...", url)
    index = fetch_remote_zip_index(url)
    logger.info(
        "Remote ZIP index loaded: %d total entries, archive_size=%.3f GB, index_bytes=%d (%d requests)",
        len(index.entries), index.archive_size / 1e9, index.bytes_downloaded, index.requests_made,
    )

    # 2. Match selected track IDs
    wanted_entries: list[RemoteZipEntry] = []
    missing_in_cd: list[int] = []
    for tid in track_ids:
        tid_str = f"{tid:06d}"
        key = f"fma_small/{tid_str[:3]}/{tid_str}.mp3"
        entry = index.entries.get(key)
        if entry is None:
            missing_in_cd.append(tid)
        else:
            wanted_entries.append(entry)

    method_counts = Counter(e.compress_method for e in wanted_entries)
    logger.info(
        "Matched %d/%d selected tracks in Central Directory (missing=%d). Compression methods: %s",
        len(wanted_entries), len(track_ids), len(missing_in_cd), dict(method_counts),
    )

    # 3. Skip tracks already extracted AND CRC-32 valid
    pending_entries: list[RemoteZipEntry] = []
    skipped_valid = 0
    for entry in wanted_entries:
        tid = _track_id_from_entry_name(entry.filename)
        out_path = _fma_local_path(dest_dir, tid)
        if out_path.is_file() and out_path.stat().st_size == entry.uncompressed_size:
            if (zlib.crc32(out_path.read_bytes()) & 0xFFFFFFFF) == entry.crc32:
                skipped_valid += 1
                continue
        pending_entries.append(entry)

    logger.info("Already extracted & CRC-32 valid: %d | Pending download: %d", skipped_valid, len(pending_entries))

    # 4. Selective byte-range extraction
    dl_stats = {
        "extracted": 0,
        "failed": 0,
        "bytes_downloaded": 0,
        "requests_made": 0,
        "batches_total": 0,
        "errors": [],
    }
    if pending_entries:
        dl_stats = extract_remote_entries(
            index=index,
            entries=pending_entries,
            output_path_fn=lambda e: _fma_local_path(dest_dir, _track_id_from_entry_name(e.filename)),
            max_workers=args.workers,
            max_gap_bytes=args.max_gap,
            logger=logger,
        )

    extract_elapsed = time.perf_counter() - t_start

    # 5. Verify CRC-32 and FFmpeg readability for all target tracks
    ffmpeg_exe = configure_ffmpeg()
    ffprobe_exe = ffmpeg_exe.parent / ("ffprobe.exe" if ffmpeg_exe.suffix == ".exe" else "ffprobe")
    entry_by_tid = {_track_id_from_entry_name(e.filename): e for e in wanted_entries}

    logger.info("Verifying CRC-32 and FFmpeg readability for %d tracks...", len(track_ids))
    verify_results = Parallel(n_jobs=int(cfg["features"].get("n_workers", 8)), backend="loky", batch_size=32)(
        delayed(_verify_single_mp3)(
            tid,
            _fma_local_path(dest_dir, tid),
            entry_by_tid[tid].crc32 if tid in entry_by_tid else 0,
            str(ffmpeg_exe),
            str(ffprobe_exe),
        )
        for tid in track_ids
    )
    verify_df = pd.DataFrame(verify_results).sort_values("track_id").reset_index(drop=True)

    total_storage_bytes = sum(
        _fma_local_path(dest_dir, tid).stat().st_size
        for tid in track_ids
        if _fma_local_path(dest_dir, tid).is_file()
    )
    total_bytes_downloaded = index.bytes_downloaded + dl_stats["bytes_downloaded"]
    total_requests = index.requests_made + dl_stats["requests_made"]

    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": f"poc_{args.limit}" if args.limit else "full_3000",
        "source_url": url,
        "full_archive_sha1_verified": False,
        "full_archive_sha1_note": (
            "Full archive SHA-1 cannot be verified when only selected byte ranges are downloaded; "
            "per-entry ZIP CRC-32 and FFmpeg decode checks were used instead."
        ),
        "target_tracks": len(track_ids),
        "matched_in_cd": len(wanted_entries),
        "missing_in_cd": missing_in_cd,
        "compression_methods": {str(k): int(v) for k, v in method_counts.items()},
        "skipped_already_valid": skipped_valid,
        "newly_extracted": dl_stats["extracted"],
        "extraction_failed": dl_stats["failed"],
        "extraction_errors": dl_stats["errors"][:20],
        "batches_total": dl_stats["batches_total"],
        "total_requests": total_requests,
        "total_bytes_downloaded": total_bytes_downloaded,
        "total_mb_downloaded": round(total_bytes_downloaded / 1e6, 2),
        "extraction_time_sec": round(extract_elapsed, 2),
        "storage_consumed_bytes": total_storage_bytes,
        "storage_consumed_mb": round(total_storage_bytes / 1e6, 2),
        "verification": {
            "valid": int((verify_df["status"] == "valid").sum()),
            "missing": int((verify_df["status"] == "missing").sum()),
            "crc_mismatch": int((verify_df["status"] == "crc_mismatch").sum()),
            "corrupted": int((verify_df["status"] == "corrupted").sum()),
            "unreadable": int((verify_df["status"] == "unreadable").sum()),
            "zero_byte": int((verify_df["status"] == "zero_byte").sum()),
        },
    }

    if args.limit is None:
        verify_df.to_csv(manifests_dir / "fma_audio_integrity.csv", index=False)
        (manifests_dir / "fma_remote_extraction_manifest.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
    else:
        verify_df.to_csv(manifests_dir / f"fma_poc_{args.limit}_integrity.csv", index=False)
        (manifests_dir / f"fma_poc_{args.limit}_manifest.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
