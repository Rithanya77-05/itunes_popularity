"""
Week 2 Script: Verify integrity of all selected FMA Small MP3 tracks.

For each track in data/manifests/fma_selected_3000.csv, verifies:
  - File existence and non-zero size
  - FFprobe metadata (duration, sample_rate, channels, codec)
  - Full FFmpeg decode via null muxer (catches truncation / corruption)

Output:
  data/manifests/fma_audio_integrity.csv   (per-track details)
  data/manifests/fma_integrity_summary.json (counts)
"""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from joblib import Parallel, delayed

from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.ffmpeg import configure_ffmpeg
from artistpulse.utils.logging_utils import setup_logging


def fma_track_path(audio_dir: Path, track_id: int) -> Path:
    tid_str = f"{int(track_id):06d}"
    return audio_dir / tid_str[:3] / f"{tid_str}.mp3"


def verify_one_track(
    track_id: int,
    file_path: Path,
    ffmpeg_exe: str,
    ffprobe_exe: str,
    expected_duration_sec: float = 30.0,
    duration_tolerance_sec: float = 2.0,
) -> dict[str, Any]:
    """Full integrity check for a single MP3 file."""
    rec: dict[str, Any] = {
        "track_id": int(track_id),
        "file_path": str(file_path),
        "file_exists": False,
        "file_size_bytes": 0,
        "duration_seconds": None,
        "sample_rate": None,
        "channels": None,
        "codec": None,
        "decode_success": False,
        "unexpected_duration": False,
        "status": "missing",
        "error_details": "",
    }

    if not file_path.is_file():
        rec["error_details"] = "file_missing"
        return rec

    rec["file_exists"] = True
    size = file_path.stat().st_size
    rec["file_size_bytes"] = int(size)
    if size == 0:
        rec["status"] = "zero_byte"
        rec["error_details"] = "zero_byte_file"
        return rec

    # 1. FFprobe metadata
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
            rec["error_details"] = f"ffprobe_error: {probe.stderr.strip()[:300]}"
            return rec

        info = json.loads(probe.stdout or "{}")
        streams = info.get("streams", [])
        if not streams:
            rec["status"] = "unreadable"
            rec["error_details"] = "no_audio_stream"
            return rec

        s = streams[0]
        dur = float(s["duration"]) if s.get("duration") else None
        rec["duration_seconds"] = dur
        rec["sample_rate"] = int(s["sample_rate"]) if s.get("sample_rate") else None
        rec["channels"] = int(s["channels"]) if s.get("channels") else None
        rec["codec"] = s.get("codec_name")

        if dur is None or abs(dur - expected_duration_sec) > duration_tolerance_sec:
            rec["unexpected_duration"] = True

    except Exception as exc:
        rec["status"] = "unreadable"
        rec["error_details"] = f"ffprobe_exception: {exc}"
        return rec

    # 2. Full-stream decode test
    try:
        dec = subprocess.run(
            [ffmpeg_exe, "-v", "error", "-i", str(file_path), "-f", "null", "-"],
            capture_output=True, text=True, timeout=60,
        )
        if dec.returncode != 0:
            rec["status"] = "corrupted"
            rec["error_details"] = f"ffmpeg_decode_error: {dec.stderr.strip()[:300]}"
            return rec
        if dec.stderr.strip():
            rec["error_details"] = f"ffmpeg_warning: {dec.stderr.strip()[:200]}"
            # Still count as valid if returncode == 0

    except Exception as exc:
        rec["status"] = "corrupted"
        rec["error_details"] = f"ffmpeg_exception: {exc}"
        return rec

    rec["decode_success"] = True
    rec["status"] = "valid"
    return rec


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    logger = setup_logging(
        "artistpulse.verify_fma_selected",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )

    manifests_dir = resolve_path(cfg, "manifests_dir")
    selection_csv = manifests_dir / "fma_selected_3000.csv"
    if not selection_csv.is_file():
        raise FileNotFoundError(f"Selection CSV not found: {selection_csv}")

    sel_df = pd.read_csv(selection_csv)
    track_ids = sel_df["track_id"].astype(int).tolist()
    audio_dir = root / "data" / "raw" / "fma_small"

    logger.info("Verifying %d tracks under %s ...", len(track_ids), audio_dir)

    ffmpeg_exe = configure_ffmpeg()
    ffprobe_exe = ffmpeg_exe.parent / (
        "ffprobe.exe" if ffmpeg_exe.suffix == ".exe" else "ffprobe"
    )
    if not ffprobe_exe.is_file():
        raise FileNotFoundError(f"ffprobe not found at {ffprobe_exe}")

    n_workers = int(cfg["features"].get("n_workers", 8))
    expected_dur = float(cfg["audio"]["clip_duration_sec"])

    results = Parallel(n_jobs=n_workers, backend="loky", batch_size=64)(
        delayed(verify_one_track)(
            tid,
            fma_track_path(audio_dir, tid),
            str(ffmpeg_exe),
            str(ffprobe_exe),
            expected_dur,
            2.0,
        )
        for tid in track_ids
    )

    df = pd.DataFrame(results).sort_values("track_id").reset_index(drop=True)

    out_csv = manifests_dir / "fma_audio_integrity.csv"
    df.to_csv(out_csv, index=False)
    logger.info("Saved integrity CSV → %s", out_csv)

    # Summary
    valid = df["status"] == "valid"
    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_tracks": int(len(df)),
        "valid": int(valid.sum()),
        "missing": int((df["status"] == "missing").sum()),
        "zero_byte": int((df["status"] == "zero_byte").sum()),
        "corrupted": int((df["status"] == "corrupted").sum()),
        "unreadable": int((df["status"] == "unreadable").sum()),
        "unexpected_duration": int(df["unexpected_duration"].sum()),
        "valid_with_warnings": int(
            (valid & (df["error_details"] != "")).sum()
        ),
    }
    (manifests_dir / "fma_integrity_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    logger.info("Integrity summary: %s", summary)

    print("\n=== Audio Integrity Summary ===")
    for k, v in summary.items():
        if k != "generated_at_utc":
            print(f"  {k:<30}: {v}")

    invalid_df = df[~valid]
    if len(invalid_df) > 0:
        print(f"\n  First 10 invalid tracks:")
        for _, row in invalid_df.head(10).iterrows():
            print(f"    track_id={row['track_id']}  status={row['status']}  "
                  f"error={row['error_details'][:80]}")


if __name__ == "__main__":
    main()
