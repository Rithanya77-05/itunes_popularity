"""Unit tests for configuration, logging, and random seed utilities."""

from __future__ import annotations

import logging
import random
from pathlib import Path

import numpy as np
import pytest

from artistpulse.utils.config import (
    find_project_root,
    load_config,
    load_genre_labels,
    resolve_path,
)
from artistpulse.utils.logging_utils import setup_logging
from artistpulse.utils.seed import set_seed


def test_find_project_root_and_load_config() -> None:
    root = find_project_root()
    assert (root / "configs" / "config.yaml").is_file()

    cfg = load_config()
    assert cfg["project"]["name"] == "ArtistPulse"
    assert cfg["project"]["seed"] == 42
    assert Path(cfg["_project_root"]) == root


def test_resolve_path_returns_absolute_path() -> None:
    cfg = load_config()
    ffmpeg_dir = resolve_path(cfg, "ffmpeg_bin_dir")
    assert ffmpeg_dir.is_absolute()
    assert ffmpeg_dir.parts[-3:] == ("tools", "ffmpeg", "bin")


def test_v1_genre_labels_load_from_central_configuration() -> None:
    labels = load_genre_labels()

    assert len(labels) == 10
    assert len(set(labels)) == len(labels)
    assert {"Classical", "Jazz"}.issubset(labels)


def test_resolve_path_raises_on_missing_key() -> None:
    cfg = load_config()
    with pytest.raises(KeyError):
        resolve_path(cfg, "nonexistent_path_key")


def test_set_seed_reproducibility() -> None:
    set_seed(123)
    py_seq_1 = [random.random() for _ in range(5)]
    np_seq_1 = np.random.rand(5)

    set_seed(123)
    py_seq_2 = [random.random() for _ in range(5)]
    np_seq_2 = np.random.rand(5)

    assert py_seq_1 == py_seq_2
    assert np.allclose(np_seq_1, np_seq_2)


def test_setup_logging_writes_to_file(tmp_path: Path) -> None:
    log_path = tmp_path / "test.log"
    logger = setup_logging(name="artistpulse_test", level="INFO", log_file=log_path)
    logger.info("Stage 1 logging check")

    for handler in logger.handlers:
        handler.flush()
        handler.close()
    logger.handlers.clear()

    content = log_path.read_text(encoding="utf-8")
    assert "Stage 1 logging check" in content
    assert isinstance(logger, logging.Logger)
