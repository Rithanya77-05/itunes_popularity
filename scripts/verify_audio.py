"""Week 2 CLI: Verify integrity of all 8,000 FMA Small MP3 tracks using FFmpeg/FFprobe."""

from __future__ import annotations

import json
from pathlib import Path

from artistpulse.data.audio_verify import resolve_fma_audio_root, verify_fma_small_integrity
from artistpulse.data.fma_metadata import extract_fma_small_metadata, load_fma_tracks
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging


def _find_tracks_csv(base_dir: Path) -> Path:
    for candidate in (base_dir / "tracks.csv", base_dir / "fma_metadata" / "tracks.csv"):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"tracks.csv not found under {base_dir}")


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    logger = setup_logging("artistpulse.verify_audio", cfg["logging"]["level"], root / cfg["logging"]["log_file"])

    tracks_csv = _find_tracks_csv(root / cfg["datasets"]["fma"]["metadata_extract_dir"])
    fma_small_df = extract_fma_small_metadata(load_fma_tracks(tracks_csv))
    track_ids = fma_small_df["track_id"].tolist()

    audio_root = resolve_fma_audio_root(root / cfg["datasets"]["fma"]["small_extract_dir"])
    manifests_dir = resolve_path(cfg, "manifests_dir")
    output_csv = manifests_dir / "fma_small_integrity.csv"

    _, summary = verify_fma_small_integrity(
        track_ids=track_ids,
        audio_root=audio_root,
        output_csv=output_csv,
        n_workers=int(cfg["features"].get("n_workers", 8)),
        expected_duration_sec=float(cfg["audio"]["clip_duration_sec"]),
        duration_tolerance_sec=2.0,
        logger=logger,
    )
    (manifests_dir / "fma_small_integrity_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    logger.info("Saved integrity CSV to %s", output_csv)


if __name__ == "__main__":
    main()
