"""Stage 2 CLI: Download and verify FMA metadata and MTG-Jamendo mood/theme metadata."""

from __future__ import annotations

from pathlib import Path

from artistpulse.data.download import (
    download_file,
    verify_and_extract_zip,
    verify_url_reachable,
)
from artistpulse.utils.config import load_config, resolve_path
from artistpulse.utils.logging_utils import setup_logging


def main() -> None:
    cfg = load_config()
    root = Path(cfg["_project_root"])
    log_file = root / cfg["logging"]["log_file"]
    logger = setup_logging("artistpulse.download_metadata", cfg["logging"]["level"], log_file)

    fma_cfg = cfg["datasets"]["fma"]
    jamendo_cfg = cfg["datasets"]["mtg_jamendo"]

    # 1. Verify source URLs before downloading
    urls = {
        "fma_metadata": fma_cfg["metadata_url"],
        "jamendo_moodtheme_tsv": jamendo_cfg["moodtheme_tsv_url"],
        "jamendo_license": jamendo_cfg["license_url"],
        "jamendo_readme": jamendo_cfg["readme_url"],
    }
    for name, url in urls.items():
        ok, status, content_len = verify_url_reachable(url)
        logger.info("URL check [%s]: reachable=%s status=%s content_length=%s", name, ok, status, content_len)
        if not ok:
            raise RuntimeError(f"Source URL unreachable for {name}: {url} (status={status})")

    # 2. Download and verify FMA metadata archive
    fma_zip = root / fma_cfg["metadata_zip"]
    fma_extract_dir = root / fma_cfg["metadata_extract_dir"]
    download_file(
        url=fma_cfg["metadata_url"],
        dest_path=fma_zip,
        expected_sha1=fma_cfg["metadata_sha1"],
        logger=logger,
    )
    members = verify_and_extract_zip(fma_zip, fma_extract_dir, logger=logger)
    logger.info("FMA metadata extracted (%d entries).", len(members))

    # 3. Download MTG-Jamendo mood/theme TSV + licensing docs
    jamendo_dir = root / jamendo_cfg["metadata_dir"]
    download_file(jamendo_cfg["moodtheme_tsv_url"], jamendo_dir / "autotagging_moodtheme.tsv", logger=logger)
    download_file(jamendo_cfg["license_url"], jamendo_dir / "LICENSE", logger=logger)
    download_file(jamendo_cfg["readme_url"], jamendo_dir / "README.md", logger=logger)

    logger.info("Stage 2 metadata acquisition complete. Manifest dir: %s", resolve_path(cfg, "manifests_dir"))


if __name__ == "__main__":
    main()
