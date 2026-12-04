"""Tests for checkpoint resume and upsert behavior in full feature extraction."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts.extract_fma_full_features import (
    _read_attempt_journal,
    merge_checkpoint_records,
    pending_track_ids,
)


def test_resume_skips_successes_and_retries_failures() -> None:
    records = {
        10: {"extraction_status": "success"},
        20: {"extraction_status": "failed"},
    }

    assert pending_track_ids([10, 20, 30], records) == [20, 30]


def test_checkpoint_upsert_replaces_failure_and_keeps_other_tracks() -> None:
    existing = [
        {"track_id": 10, "extraction_status": "failed", "attempt_count": 1},
        {"track_id": 20, "extraction_status": "success", "attempt_count": 1},
    ]
    updates = [
        {"track_id": 10, "extraction_status": "success", "attempt_count": 2},
        {"track_id": 30, "extraction_status": "success", "attempt_count": 1},
    ]

    merged = merge_checkpoint_records(existing, updates)

    assert [record["track_id"] for record in merged] == [10, 20, 30]
    assert merged[0]["extraction_status"] == "success"
    assert merged[0]["attempt_count"] == 2
    assert merged[1] == existing[1]


def test_checkpoint_upsert_rejects_duplicate_rows() -> None:
    duplicate = {"track_id": 1, "extraction_status": "success"}
    with pytest.raises(ValueError, match="duplicate"):
        merge_checkpoint_records([duplicate, duplicate], [])


def test_attempt_journal_reconstructs_latest_track_state(tmp_path: Path) -> None:
    journal = tmp_path / "attempts.jsonl"
    events = [
        {
            "track_id": 10,
            "genre_top": "Rock",
            "extraction_status": "failed",
            "error_message": "temporary read failure",
            "attempt_count": 1,
        },
        {
            "track_id": 10,
            "genre_top": "Rock",
            "extraction_status": "success",
            "error_message": "",
            "attempt_count": 2,
            "feature_1": 0.25,
        },
    ]
    journal.write_text(
        "".join(json.dumps(event) + "\n" for event in events),
        encoding="utf-8",
    )

    latest, attempts = _read_attempt_journal(
        journal,
        expected_genres={10: "Rock"},
        feature_columns=["feature_1"],
    )

    assert latest[10]["extraction_status"] == "success"
    assert latest[10]["feature_1"] == 0.25
    assert attempts[10] == 2
