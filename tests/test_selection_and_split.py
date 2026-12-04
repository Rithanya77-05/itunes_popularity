"""Tests for Week 2: Track selection, splits, and dataset integrity."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = PROJECT_ROOT / "data" / "manifests"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_selection() -> pd.DataFrame:
    p = MANIFESTS / "fma_selected_3000.csv"
    if not p.is_file():
        pytest.skip("fma_selected_3000.csv not generated yet")
    return pd.read_csv(p)


def _load_split(name: str) -> pd.DataFrame:
    p = MANIFESTS / f"fma_{name}.csv"
    if not p.is_file():
        pytest.skip(f"fma_{name}.csv not generated yet")
    return pd.read_csv(p)


# ---------------------------------------------------------------------------
# Selection tests
# ---------------------------------------------------------------------------

class TestTrackSelection:
    def test_total_count(self):
        """Selection contains only the 2,997 tracks verified as readable."""
        df = _load_selection()
        assert len(df) == 2997, f"Expected 2997, got {len(df)}"

    def test_no_duplicate_track_ids(self):
        """No track ID must appear more than once."""
        df = _load_selection()
        dupes = df[df["track_id"].duplicated()]
        assert len(dupes) == 0, f"Duplicate track_ids: {dupes['track_id'].tolist()[:10]}"

    def test_genre_balance(self):
        """Audio-invalid source tracks remain excluded from their genres."""
        df = _load_selection()
        counts = df["genre_top"].value_counts()
        assert len(counts) == 8, f"Expected 8 genres, got {len(counts)}"
        expected = {
            "Electronic": 374,
            "Experimental": 374,
            "Folk": 375,
            "Hip-Hop": 375,
            "Instrumental": 375,
            "International": 375,
            "Pop": 375,
            "Rock": 374,
        }
        assert counts.to_dict() == expected

    def test_all_eight_genres_present(self):
        """All 8 FMA Small top-level genres must be represented."""
        expected = {
            "Electronic", "Experimental", "Folk", "Hip-Hop",
            "Instrumental", "International", "Pop", "Rock",
        }
        df = _load_selection()
        present = set(df["genre_top"].unique())
        assert present == expected, f"Missing genres: {expected - present}"

    def test_artist_cap_respected(self):
        """No artist should contribute more than 10 tracks per genre."""
        df = _load_selection()
        for genre, gdf in df.groupby("genre_top"):
            per_artist = gdf["artist_id"].value_counts()
            over_cap = per_artist[per_artist > 10]
            assert len(over_cap) == 0, (
                f"Genre '{genre}': artist(s) over cap: {over_cap.to_dict()}"
            )

    def test_reproducibility(self):
        """Running selection again must produce the identical CSV."""
        from scripts.select_tracks import select_tracks
        tracks_csv = None
        for p in [
            PROJECT_ROOT / "data" / "raw" / "fma" / "fma_metadata" / "tracks.csv",
            PROJECT_ROOT / "data" / "raw" / "fma" / "fma_metadata" / "fma_metadata" / "tracks.csv",
        ]:
            if p.is_file():
                tracks_csv = p
                break
        if tracks_csv is None:
            pytest.skip("tracks.csv not found")

        df1, _ = select_tracks(tracks_csv, seed=42)
        df2, _ = select_tracks(tracks_csv, seed=42)
        pd.testing.assert_frame_equal(df1.reset_index(drop=True), df2.reset_index(drop=True))

    def test_summary_json_exists(self):
        """Selection summary JSON must exist and report 3,000 tracks."""
        p = MANIFESTS / "fma_selection_summary.json"
        if not p.is_file():
            pytest.skip("fma_selection_summary.json not generated yet")
        summary = json.loads(p.read_text())
        assert summary["total_selected"] == 2997
        assert summary["seed"] == 42


# ---------------------------------------------------------------------------
# Split tests
# ---------------------------------------------------------------------------

class TestArtistAwareSplit:
    def test_split_files_exist(self):
        """All three split CSVs must exist."""
        for name in ("train", "val", "test"):
            p = MANIFESTS / f"fma_{name}.csv"
            assert p.is_file(), f"Missing {p.name}"

    def test_no_track_overlap_between_splits(self):
        """No track ID should appear in more than one split."""
        train = _load_split("train")
        val   = _load_split("val")
        test  = _load_split("test")
        tr_ids = set(train["track_id"])
        va_ids = set(val["track_id"])
        te_ids = set(test["track_id"])
        assert len(tr_ids & va_ids) == 0, f"Train∩Val track overlap: {tr_ids & va_ids}"
        assert len(tr_ids & te_ids) == 0, f"Train∩Test track overlap: {tr_ids & te_ids}"
        assert len(va_ids & te_ids) == 0, f"Val∩Test track overlap: {va_ids & te_ids}"

    def test_no_artist_overlap_between_splits(self):
        """Zero artist overlap is the most important invariant."""
        train = _load_split("train")
        val   = _load_split("val")
        test  = _load_split("test")
        tr_a = set(train["artist_id"].dropna().astype(int))
        va_a = set(val["artist_id"].dropna().astype(int))
        te_a = set(test["artist_id"].dropna().astype(int))
        assert len(tr_a & va_a) == 0, f"Train∩Val artist overlap: {tr_a & va_a}"
        assert len(tr_a & te_a) == 0, f"Train∩Test artist overlap: {tr_a & te_a}"
        assert len(va_a & te_a) == 0, f"Val∩Test artist overlap: {va_a & te_a}"

    def test_total_counts_match_selection(self):
        """Sum of train+val+test must equal the total selected tracks."""
        df = _load_selection()
        train = _load_split("train")
        val   = _load_split("val")
        test  = _load_split("test")
        total = len(train) + len(val) + len(test)
        assert total == len(df), f"Split total {total} != selection {len(df)}"

    def test_genre_representation_in_all_splits(self):
        """Every genre must appear in every split (no empty splits)."""
        expected_genres = {
            "Electronic", "Experimental", "Folk", "Hip-Hop",
            "Instrumental", "International", "Pop", "Rock",
        }
        for split_name in ("train", "val", "test"):
            df = _load_split(split_name)
            present = set(df["genre_top"].unique())
            missing = expected_genres - present
            assert len(missing) == 0, f"Split '{split_name}' missing genres: {missing}"

    def test_train_is_largest_split(self):
        """Training split must be the largest (≥ 60% of total)."""
        df = _load_selection()
        train = _load_split("train")
        val   = _load_split("val")
        test  = _load_split("test")
        assert len(train) > len(val), "Train must be larger than val"
        assert len(train) > len(test), "Train must be larger than test"
        assert len(train) >= 0.6 * len(df), (
            f"Train ({len(train)}) is < 60% of total ({len(df)})"
        )

    def test_split_analysis_report_exists(self):
        """The split analysis markdown must have been written."""
        p = PROJECT_ROOT / "reports" / "week2" / "split_analysis.md"
        assert p.is_file(), f"Missing split analysis report: {p}"
        content = p.read_text(encoding="utf-8")
        assert "overlap_free" in content.lower() or "artist overlap" in content.lower()
