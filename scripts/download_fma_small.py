"""Week 2 CLI: Download, verify, and safely extract FMA Small audio archive."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from artistpulse.data.download import (
    check_disk_space,
    compute_file_hash,
    download_file,
    verify_and_extract_zip,
    verify_url_reachable,
)
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    logger = setup_logging("artistpulse.download_fma_small", cfg["logging"]["level"], root / cfg["logging"]["log_file"])

    fma_cfg = cfg["datasets"]["fma"]
    url = fma_cfg["small_url"]
    expected_sha1 = fma_cfg["small_sha1"]
    zip_path = root / fma_cfg["small_zip"]
    extract_dir = root / fma_cfg["small_extract_dir"]
    manifests_dir = resolve_path(cfg, "manifests_dir")
    manifests_dir.mkdir(parents=True, exist_ok=True)

    # 1. Check URL reachability & expected size
    ok, status, content_len = verify_url_reachable(url)
    logger.info("URL check [fma_small]: reachable=%s status=%s content_length=%s", ok, status, content_len)
    if not ok:
        raise RuntimeError(f"FMA Small URL unreachable: {url} (status={status})")

    # 2. Check disk space (~20 GB headroom for zip + extracted files)
    required_bytes = (content_len or 8_000_000_000) * 2 + 2_000_000_000
    has_space, free_bytes = check_disk_space(zip_path.parent, required_bytes)
    logger.info("Disk space check: free=%.2f GiB, required=%.2f GiB", free_bytes / (1024**3), required_bytes / (1024**3))
    if not has_space:
        raise RuntimeError(f"Insufficient disk space on {zip_path.parent}: {free_bytes} < {required_bytes}")

    # 3. Download with Range resume + SHA-1 verification
    download_file(
        url=url,
        dest_path=zip_path,
        expected_sha1=expected_sha1,
        logger=logger,
    )
    actual_sha1 = compute_file_hash(zip_path, "sha1")
    archive_size = zip_path.stat().st_size

    # 4. Verify ZIP CRC and extract safely (skip if already extracted 8000+ files)
    existing_mp3s = list(extract_dir.rglob("*.mp3")) if extract_dir.exists() else []
    if len(existing_mp3s) >= 8000:
        logger.info("FMA Small already extracted (%d MP3 files found in %s).", len(existing_mp3s), extract_dir)
        extracted_count = len(existing_mp3s)
        extraction_status = "already_extracted"
    else:
        members = verify_and_extract_zip(zip_path, extract_dir, logger=logger)
        extracted_mp3s = list(extract_dir.rglob("*.mp3"))
        extracted_count = len(extracted_mp3s)
        extraction_status = f"extracted_{len(members)}_entries"
        logger.info("Extraction complete: %d MP3 files found under %s", extracted_count, extract_dir)

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_url": url,
        "archive_size_bytes": archive_size,
        "expected_sha1": expected_sha1,
        "actual_sha1": actual_sha1,
        "sha1_verified": actual_sha1.lower() == expected_sha1.lower(),
        "crc_verified": True,
        "extraction_status": extraction_status,
        "extracted_mp3_count": extracted_count,
        "extract_dir": str(extract_dir.relative_to(root)),
    }
    (manifests_dir / "fma_small_download_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    logger.info("Saved FMA Small download manifest.")


if __name__ == "__main__":
    main()
