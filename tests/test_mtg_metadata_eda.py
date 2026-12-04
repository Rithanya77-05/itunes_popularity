"""Focused tests for Stage 1.1 MTG-Jamendo metadata EDA."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from artistpulse.data.jamendo_eda import (
    GENRES,
    Track,
    analyze_tracks,
    read_tracks,
    verify_manifest,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = PROJECT_ROOT / "data" / "mtg_jamendo"
RAW = DATASET_ROOT / "metadata" / "raw"


@pytest.fixture(scope="module")
def dataset():
    inputs = verify_manifest(DATASET_ROOT)
    source = read_tracks(inputs["raw_30s_cleantags_50artists.tsv"]["path"])
    split_tracks = {
        "train": read_tracks(inputs["autotagging-train.tsv"]["path"]),
        "validation": read_tracks(inputs["autotagging-validation.tsv"]["path"]),
        "test": read_tracks(inputs["autotagging-test.tsv"]["path"]),
    }
    return source, split_tracks


@pytest.fixture(scope="module")
def summary(dataset):
    source, splits = dataset
    return analyze_tracks(source, splits)


def test_manifest_integrity_and_pinned_split_identities():
    inputs = verify_manifest(DATASET_ROOT)
    assert set(inputs) == {
        "raw_30s_cleantags_50artists.tsv",
        "autotagging-train.tsv",
        "autotagging-validation.tsv",
        "autotagging-test.tsv",
    }
    assert inputs["autotagging-train.tsv"]["source_url"].endswith(
        "/data/splits/split-0/autotagging-train.tsv"
    )
    assert inputs["autotagging-validation.tsv"]["source_url"].endswith(
        "/data/splits/split-0/autotagging-validation.tsv"
    )
    assert inputs["autotagging-test.tsv"]["source_url"].endswith(
        "/data/splits/split-0/autotagging-test.tsv"
    )


def test_variable_width_and_comma_expanded_official_tags(tmp_path: Path):
    path = tmp_path / "fixture.tsv"
    path.write_text(
        "TRACK_ID\tARTIST_ID\tALBUM_ID\tPATH\tDURATION\tTAGS\n"
        "track_1\tartist_1\talbum_1\t01/1.mp3\t30.0\t"
        "genre---rock,pop\tmood/theme---happy\n",
        encoding="utf-8",
    )
    rows = read_tracks(path)
    assert len(rows) == 1
    assert rows[0].tags == frozenset(
        {"genre---rock", "genre---pop", "mood/theme---happy"}
    )


def test_real_genre_counts_artist_counts_and_cardinality(summary):
    assert summary["source_tracks"] == 55_609
    assert summary["source_artists"] == 3_565
    expected = {
        "genre---electronic": (16_480, 1_546),
        "genre---rock": (6_865, 1_019),
        "genre---pop": (7_805, 993),
        "genre---experimental": (3_941, 598),
        "genre---classical": (5_602, 567),
        "genre---jazz": (2_371, 402),
        "genre---folk": (2_498, 347),
        "genre---hiphop": (2_657, 335),
    }
    observed = {
        tag: (
            summary["genre_counts"][tag]["tracks"],
            summary["genre_counts"][tag]["artists"],
        )
        for tag in GENRES
    }
    assert observed == expected
    assert summary["cardinality"] == {
        0: 16_077,
        1: 31_700,
        2: 7_046,
        3: 719,
        4: 65,
        5: 2,
        6: 0,
        7: 0,
        8: 0,
    }


def test_official_splits_are_disjoint_and_track_artist_consistent(summary):
    assert summary["splits"]["track_overlap"]["train"]["validation"] == 0
    assert summary["splits"]["track_overlap"]["train"]["test"] == 0
    assert summary["splits"]["track_overlap"]["validation"]["test"] == 0
    assert summary["splits"]["artist_overlap"]["train"]["validation"] == 0
    assert summary["splits"]["artist_overlap"]["train"]["test"] == 0
    assert summary["splits"]["artist_overlap"]["validation"]["test"] == 0
    assert summary["splits"]["split_tracks_absent_from_source"] == 0


def test_cooccurrence_concentration_and_designs(summary):
    rock_pop = summary["cooccurrence_counts"]["genre---rock"]["genre---pop"]
    assert rock_pop == 1_836
    assert summary["jaccard"]["genre---rock"]["genre---pop"] == pytest.approx(
        rock_pop / (6_865 + 7_805 - rock_pop)
    )
    assert summary["genre_counts"]["genre---electronic"]["concentration"]["hhi"] > 0
    assert summary["designs"]["A_all_selected"]["tracks"] == 39_532
    assert summary["designs"]["B_one_or_two"]["tracks"] == 38_746
    assert summary["designs"]["B_one_to_three"]["tracks"] == 39_465
    assert summary["designs"]["C_mutually_exclusive"]["tracks"] == 31_700


def test_pairwise_rates_and_artist_cross_track_attribution(summary):
    pair = next(
        item
        for item in summary["pairwise"]
        if item["left"] == "genre---electronic"
        and item["right"] == "genre---experimental"
    )
    assert pair["tracks"] == 2_046
    assert pair["rate_all_tracks"] == pytest.approx(2_046 / 55_609)
    assert pair["jaccard"] == pytest.approx(
        2_046 / (16_480 + 3_941 - 2_046)
    )
    assert pair["shared_artists_only_across_tracks"] <= pair["shared_artists"]
    assert pair["shared_artists_only_across_tracks_rate"] == pytest.approx(
        pair["shared_artists_only_across_tracks"] / pair["shared_artists"]
    )


def test_design_cohorts_are_bounded_by_official_split_union(summary):
    assert summary["splits"]["source_tracks_missing_from_splits"] == 84
    assert summary["designs"]["A_all_selected"]["per_split"] == {
        "train": 23_048,
        "validation": 7_977,
        "test": 8_507,
    }


def test_analysis_output_is_deterministic():
    source = [
        _track("track_1", "artist_1", "genre---rock", "genre---pop"),
        _track("track_2", "artist_2", "genre---electronic"),
        _track("track_3", "artist_3", "genre---classical"),
    ]
    splits = {
        "train": [source[0]],
        "validation": [source[1]],
        "test": [source[2]],
    }
    first = analyze_tracks(source, splits)
    second = analyze_tracks(source, splits)
    assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)


def _track(track_id: str, artist_id: str, *tags: str) -> Track:
    return Track(
        track_id=track_id,
        artist_id=artist_id,
        duration=30.0,
        tags=frozenset(tags),
    )
