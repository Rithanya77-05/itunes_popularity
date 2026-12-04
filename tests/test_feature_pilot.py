"""Tests for deterministic pilot selection and explicit failure retention."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.extract_fma_pilot_features import (
    EXPECTED_GENRES,
    extract_pilot_records,
    select_pilot_tracks,
)


def _selection() -> pd.DataFrame:
    rows = []
    track_id = 1000
    for genre in sorted(EXPECTED_GENRES):
        for _ in range(20):
            rows.append({"track_id": track_id, "genre_top": genre})
            track_id += 1
    return pd.DataFrame(rows)


def test_pilot_selection_is_balanced_deterministic_and_non_mutating() -> None:
    selection = _selection()
    original = selection.copy(deep=True)

    first = select_pilot_tracks(selection, seed=42, n_tracks=100)
    second = select_pilot_tracks(selection, seed=42, n_tracks=100)

    pd.testing.assert_frame_equal(first, second)
    pd.testing.assert_frame_equal(selection, original)
    assert len(first) == 100
    assert first["track_id"].is_unique
    counts = first["genre_top"].value_counts()
    assert set(counts.index) == EXPECTED_GENRES
    assert set(counts.tolist()) == {12, 13}


def test_pilot_extraction_keeps_failed_attempts() -> None:
    pilot = select_pilot_tracks(_selection(), seed=42, n_tracks=100)

    def fake_extractor(**kwargs):
        track_id = kwargs["track_id"]
        if track_id == int(pilot.iloc[0]["track_id"]):
            return {
                "track_id": track_id,
                "genre_top": kwargs["genre_top"],
                "extraction_status": "failed",
                "error_message": "test decode failure",
            }
        return {
            "track_id": track_id,
            "genre_top": kwargs["genre_top"],
            "extraction_status": "success",
            "error_message": "",
            "mfcc_1_mean": 0.5,
        }

    records, elapsed = extract_pilot_records(
        pilot=pilot,
        audio_root=Path("."),
        audio_cfg={},
        features_cfg={},
        extractor=fake_extractor,
    )

    assert len(records) == 100
    assert elapsed >= 0
    assert sum(record["extraction_status"] == "success" for record in records) == 99
    failed = [record for record in records if record["extraction_status"] == "failed"]
    assert len(failed) == 1
    assert failed[0]["error_message"] == "test decode failure"
