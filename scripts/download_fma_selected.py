"""
Week 2 Script: Download FMA Small archive and extract only the 3,000 selected tracks.

The SWITCH.ch server only serves the monolithic fma_small.zip (7.68 GB).
Individual file access returns HTTP 404. This script:

  1. Verifies the existing .part file (if any) and reports storage implications
     before starting the download.
  2. Downloads the full archive with HTTP Range-based resume.
  3. Verifies SHA-1 of the downloaded archive.
  4. Extracts ONLY the 3,000 selected MP3 files (not all 8,000) from the ZIP.
  5. Saves extracted files to data/raw/fma_small/{folder}/{track_id}.mp3.
  6. Writes a download manifest JSON.

STORAGE NOTE (shown before download begins):
  Full archive  : ~7.68 GB compressed
  Extracted 3k  : ~2.88 GB (375 KB/track avg)
  Existing .part: reported before proceeding
"""

from __future__ import annotations

import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from artistpulse.data.download import (
    check_disk_space,
    compute_file_hash,
    download_file,
    verify_url_reachable,
)
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging

# Expected SHA-1 from official FMA GitHub (mdeff/fma)
EXPECTED_SHA1 = "ade154f733639d52e35e32f5593efe5be76c6d70"


def fma_track_zip_path(track_id: int) -> str:
    """Return the path of a track inside fma_small.zip."""
    tid_str = f"{int(track_id):06d}"
    return f"fma_small/{tid_str[:3]}/{tid_str}.mp3"


def extract_selected_tracks(
    zip_path: Path,
    track_ids: list[int],
    dest_dir: Path,
    logger,
) -> dict:
    """Extract only the selected 3,000 tracks from the ZIP archive.

    Returns a dict with counts: extracted, already_present, missing_in_zip, errors.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    result = {"extracted": 0, "already_present": 0, "missing_in_zip": 0, "errors": 0}

    logger.info(
        "Extracting %d selected tracks from %s → %s",
        len(track_ids), zip_path.name, dest_dir,
    )

    with zipfile.ZipFile(zip_path, "r") as zf:
        logger.info("Verifying ZIP CRC integrity (testzip) before extraction...")
        bad_member = zf.testzip()
        if bad_member is not None:
            raise zipfile.BadZipFile(f"ZIP CRC check failed on member: {bad_member}")
        logger.info("ZIP CRC integrity verified (all entries OK).")

        zip_names = set(zf.namelist())
        for i, tid in enumerate(track_ids):
            inner = fma_track_zip_path(tid)
            tid_str = f"{int(tid):06d}"
            folder = tid_str[:3]
            out_path = dest_dir / folder / f"{tid_str}.mp3"

            if out_path.is_file() and out_path.stat().st_size > 0:
                result["already_present"] += 1
                continue

            if inner not in zip_names:
                logger.warning("Track %d not found in ZIP as '%s'", tid, inner)
                result["missing_in_zip"] += 1
                continue

            # Zip-Slip protection
            out_path.parent.mkdir(parents=True, exist_ok=True)
            resolved = out_path.resolve()
            if not str(resolved).startswith(str(dest_dir.resolve())):
                logger.error("Zip-Slip attempt detected for track %d", tid)
                result["errors"] += 1
                continue

            try:
                data = zf.read(inner)
                out_path.write_bytes(data)
                result["extracted"] += 1
            except Exception as exc:
                logger.error("Failed to extract track %d: %s", tid, exc)
                result["errors"] += 1

            if (i + 1) % 500 == 0:
                logger.info("Extracted %d / %d tracks...", i + 1, len(track_ids))

    logger.info("Extraction complete: %s", result)
    return result


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    logger = setup_logging(
        "artistpulse.download_fma_selected",
        cfg["logging"]["level"],
        root / cfg["logging"]["log_file"],
    )

    fma_cfg = cfg["datasets"]["fma"]
    url = fma_cfg["small_url"]
    zip_path = root / fma_cfg["small_zip"]
    part_path = zip_path.with_suffix(".zip.part")
    dest_dir = root / "data" / "raw" / "fma_small"
    manifests_dir = resolve_path(cfg, "manifests_dir")
    manifests_dir.mkdir(parents=True, exist_ok=True)

    # --- Load selected track IDs ---
    selection_csv = manifests_dir / "fma_selected_3000.csv"
    if not selection_csv.is_file():
        raise FileNotFoundError(
            f"Selection CSV not found: {selection_csv}. Run select_tracks.py first."
        )

    import pandas as pd
    sel_df = pd.read_csv(selection_csv)
    track_ids = sel_df["track_id"].astype(int).tolist()
    logger.info("Loaded %d selected track IDs from selection CSV.", len(track_ids))

    # --- Report existing state before touching anything ---
    logger.info("=== Storage Assessment ===")
    if part_path.is_file():
        part_size = part_path.stat().st_size
        logger.info(
            "Existing partial archive: %s  size=%.3f GB  (%.1f%% of full archive)",
            part_path, part_size / 1e9, 100 * part_size / 7_679_594_875,
        )
    if zip_path.is_file():
        logger.info(
            "Full archive already present: %s  size=%.3f GB", zip_path, zip_path.stat().st_size / 1e9
        )
    existing_mp3s = list(dest_dir.rglob("*.mp3")) if dest_dir.exists() else []
    logger.info(
        "Selected audio already extracted: %d / %d tracks", len(existing_mp3s), len(track_ids)
    )

    # --- Check if extraction is already complete ---
    if len(existing_mp3s) >= len(track_ids):
        logger.info("All %d selected tracks already extracted. Skipping download.", len(track_ids))
        _write_manifest(manifests_dir, root, zip_path, url, track_ids, dest_dir,
                        {"already_present": len(track_ids), "extracted": 0, "missing_in_zip": 0, "errors": 0},
                        "already_complete", logger)
        return

    # --- URL reachability check ---
    ok, status, content_len = verify_url_reachable(url)
    logger.info("URL check: reachable=%s status=%s size=%.3f GB",
                ok, status, (content_len or 0) / 1e9)
    if not ok:
        raise RuntimeError(f"FMA archive URL unreachable: {url}")

    # --- Storage requirements ---
    # Need: full archive (~7.68 GB) + extracted 3k tracks (~2.88 GB) + 10% headroom
    archive_size = content_len or 7_679_594_875
    required = int(archive_size + 2_900_000_000 + 1_000_000_000)
    has_space, free_bytes = check_disk_space(zip_path.parent, required)
    logger.info(
        "Disk: free=%.2f GB  required=%.2f GB (archive + 3k extracted + headroom)",
        free_bytes / 1e9, required / 1e9,
    )

    # Print storage implications clearly
    print("\n" + "=" * 60)
    print("STORAGE IMPLICATIONS")
    print("=" * 60)
    print(f"  Full archive download : ~7.68 GB")
    print(f"  3,000 extracted MPs3 : ~2.88 GB")
    print(f"  Total required       : ~{required/1e9:.1f} GB")
    print(f"  Available on D:\\     : {free_bytes/1e9:.2f} GB")
    print(f"  {'SUFFICIENT' if has_space else 'INSUFFICIENT'}")
    if part_path.is_file():
        print(f"\n  Existing .part file  : {part_path.stat().st_size/1e9:.3f} GB")
        print(f"  (Resume will continue from this point)")
    print("=" * 60 + "\n")

    if not has_space:
        raise RuntimeError(
            f"Insufficient disk space: {free_bytes/1e9:.2f} GB available, "
            f"{required/1e9:.2f} GB required."
        )

    # --- Download with Range-based resume ---
    download_file(url=url, dest_path=zip_path, expected_sha1=EXPECTED_SHA1, logger=logger)
    actual_sha1 = compute_file_hash(zip_path, "sha1")
    logger.info(
        "Archive downloaded and verified: SHA-1 match=%s",
        actual_sha1.lower() == EXPECTED_SHA1.lower(),
    )

    # --- Extract only selected tracks ---
    extract_result = extract_selected_tracks(zip_path, track_ids, dest_dir, logger)

    _write_manifest(manifests_dir, root, zip_path, url, track_ids, dest_dir,
                    extract_result, "downloaded_and_extracted", logger)


def _write_manifest(manifests_dir, root, zip_path, url, track_ids, dest_dir,
                    extract_result, status, logger):
    import pandas as pd
    final_mp3s = list(dest_dir.rglob("*.mp3")) if dest_dir.exists() else []
    actual_sha1 = compute_file_hash(zip_path, "sha1") if zip_path.is_file() else "N/A"
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_url": url,
        "archive_size_bytes": zip_path.stat().st_size if zip_path.is_file() else 0,
        "expected_sha1": EXPECTED_SHA1,
        "actual_sha1": actual_sha1,
        "sha1_verified": actual_sha1.lower() == EXPECTED_SHA1.lower() if zip_path.is_file() else False,
        "selected_tracks_target": len(track_ids),
        "extracted_mp3_count": len(final_mp3s),
        "extraction_result": extract_result,
        "extract_dir": str(dest_dir.relative_to(root)),
        "status": status,
    }
    out_path = manifests_dir / "fma_download_manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    logger.info("Saved download manifest → %s", out_path)
    print(f"\nDownload manifest saved. Extracted {len(final_mp3s)} MP3 files to {dest_dir}")


if __name__ == "__main__":
    main()
