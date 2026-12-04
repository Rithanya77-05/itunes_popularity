"""Unit tests for FMA and MTG-Jamendo metadata parsers and split feasibility."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from artistpulse.data.fma_metadata import (
    analyze_fma_hierarchy_and_official_split,
    analyze_fma_small,
    evaluate_stratified_group_kfold,
    extract_fma_small_metadata,
    load_fma_tracks,
)
from artistpulse.data.jamendo_metadata import (
    analyze_jamendo_moodtheme,
    load_jamendo_moodtheme_tsv,
)


def _write_mock_fma_tracks_csv(path: Path) -> None:
    """Create a minimal 2-level header FMA tracks.csv fixture."""
    rows = [
        ",album,artist,artist,set,set,track,track,track,track",
        "track_id,id,id,name,split,subset,duration,genre_top,license,title",
        "2,10,100,Artist A,training,small,30,Rock,CC-BY,Song 1",
        "3,10,100,Artist A,training,small,30,Rock,CC-BY,Song 2",
        "4,11,101,Artist B,validation,small,30,Pop,CC-BY,Song 3",
        "5,12,102,Artist C,test,small,30,Rock,CC-BY,Song 4",
        "6,13,103,Artist D,training,small,30,Pop,CC-BY,Song 5",
        "7,14,104,Artist E,training,small,30,Rock,CC-BY,Song 6",
        "8,15,105,Artist F,training,small,30,Pop,CC-BY,Song 7",
        "9,16,106,Artist G,training,medium,30,Jazz,CC-BY,Excluded",
    ]
    path.write_text("\n".join(rows), encoding="utf-8")


def test_fma_metadata_parser_and_sgkf(tmp_path: Path) -> None:
    csv_path = tmp_path / "tracks.csv"
    _write_mock_fma_tracks_csv(csv_path)

    tracks = load_fma_tracks(csv_path)
    small = extract_fma_small_metadata(tracks)
    assert len(small) == 7
    assert set(small["genre_top"]) == {"Rock", "Pop"}

    stats = analyze_fma_small(small)
    assert stats["n_tracks"] == 7
    assert stats["n_artists"] == 6
    assert stats["duplicate_track_ids"] == 0

    summary, folds_df = evaluate_stratified_group_kfold(small, n_splits=3, random_state=42)
    assert summary.artist_overlap_count == 0
    assert len(folds_df) == 3
    assert sum(summary.fold_sizes) == 7

    genres_df = pd.DataFrame(
        {"title": ["Rock", "Pop"], "top_level": [1, 2]},
        index=[1, 2],
    )
    hierarchy = analyze_fma_hierarchy_and_official_split(tracks, genres_df, small)
    assert hierarchy["full_fma_total_tracks"] == 8
    assert hierarchy["top_level_genre_count"] == 2
    assert hierarchy["official_split_artist_overlap"]["train_val"] == 0


def test_jamendo_tsv_parser_and_analysis(tmp_path: Path) -> None:
    tsv_path = tmp_path / "autotagging_moodtheme.tsv"
    lines = [
        "TRACK_ID\tARTIST_ID\tALBUM_ID\tPATH\tDURATION\tTAGS",
        "track_1\tartist_1\talbum_1\t01/1.mp3\t180.5\tmood/theme---happy\tmood/theme---energetic",
        "track_2\tartist_1\talbum_1\t01/2.mp3\t200.0\tmood/theme---happy",
        "track_3\tartist_2\talbum_2\t02/3.mp3\t150.0\tmood/theme---sad\tmood/theme---calm",
    ]
    tsv_path.write_text("\n".join(lines), encoding="utf-8")

    df = load_jamendo_moodtheme_tsv(tsv_path)
    assert len(df) == 3
    assert list(df["n_tags"]) == [2, 1, 2]

    stats = analyze_jamendo_moodtheme(df, top_cooccurrence_k=5)
    assert stats["n_tracks"] == 3
    assert stats["n_unique_tags"] == 4
    assert stats["n_artists"] == 2
    assert stats["duplicate_track_ids"] == 0
    assert stats["missing_counts"]["zero_tag_rows"] == 0
    assert isinstance(stats["tag_frequencies"], pd.DataFrame)
    assert len(stats["top_cooccurrences"]) == 2
