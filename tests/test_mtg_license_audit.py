"""Focused tests for conservative MTG-Jamendo track-license review."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from artistpulse.data.jamendo_eda import Track, read_tracks, verify_manifest
from artistpulse.data.jamendo_license_audit import (
    REGISTER_FIELDS,
    build_register,
    classify_license_identifier,
    conservative_evidence_status,
    is_verified_eligible,
    license_disposition,
    load_and_audit,
    _render_reports,
    write_register,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = PROJECT_ROOT / "data" / "mtg_jamendo"


@pytest.fixture(scope="module")
def audit():
    return load_and_audit(PROJECT_ROOT)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("CC0 1.0", "CC0"),
        ("CC BY 4.0", "CC BY"),
        ("https://creativecommons.org/licenses/by/4.0/", "CC BY"),
        ("CC BY-SA 4.0", "CC BY-SA"),
        ("CC BY-NC 4.0", "CC BY-NC"),
        ("CC BY-NC-SA 4.0", "CC BY-NC-SA"),
        ("CC BY-ND 4.0", "CC BY-ND"),
        ("CC BY-NC-ND 4.0", "CC BY-NC-ND"),
        ("", "MISSING"),
        (None, "MISSING"),
        ("Jamendo Custom License", "UNKNOWN"),
    ],
)
def test_license_identifier_classification(value, expected):
    assert classify_license_identifier(value) == expected


def test_family_disposition_does_not_grant_track_eligibility():
    assert license_disposition("CC BY") == "POTENTIALLY_COMPATIBLE_REQUIRES_VERIFICATION"
    assert license_disposition("CC BY-NC-SA") == "RESTRICTED_OR_REQUIRES_HUMAN_REVIEW"
    assert license_disposition("CC BY-ND") == "RESTRICTED_OR_REQUIRES_HUMAN_REVIEW"
    assert license_disposition("UNKNOWN") == "UNKNOWN"


def test_missing_or_unlinked_evidence_stays_unverified():
    assert conservative_evidence_status(None, None, None) == "NOT_VERIFIED"
    assert conservative_evidence_status("CC BY 4.0", None, "official README") == "NOT_VERIFIED"
    assert conservative_evidence_status(
        "CC BY 4.0",
        "https://jamendo.example/track/1",
        "official track page",
    ) == "REQUIRES_HUMAN_REVIEW"
    assert not is_verified_eligible(
        {
            "license_family": "CC BY",
            "verification_status": "NOT_VERIFIED",
            "human_review_required": "true",
        }
    )
    assert not is_verified_eligible(
        {
            "license_family": "CC BY",
            "verification_status": "REQUIRES_HUMAN_REVIEW",
            "human_review_required": "true",
        }
    )
    assert not is_verified_eligible(
        {
            "license_family": "UNKNOWN",
            "verification_status": "VERIFIED_ELIGIBLE",
            "human_review_required": "false",
            "license_url": "https://example.test/license",
            "track_page_url": "https://example.test/track",
            "evidence_source": "test fixture",
        }
    )


def test_real_candidate_aggregation_is_conservative(audit):
    rows, summary, _ = audit
    assert len(rows) == 39_532
    assert summary["candidate_tracks"] == 39_532
    assert summary["candidate_artists"] == 3_034
    assert summary["license_evidence_tracks"] == 0
    assert summary["provisionally_compatible_tracks"] == 0
    assert summary["verified_eligible_tracks"] == 0
    assert summary["verified_eligible_artists"] == 0
    assert summary["known_restricted_license_tracks"] == 0
    assert summary["missing_or_unverifiable_tracks"] == 39_532
    assert summary["human_review_tracks"] == 39_532
    assert sum(item["candidate_tracks"] for item in summary["genres"].values()) == 48_219
    assert summary["splits"]["train"]["candidate_tracks"] == 23_048
    assert summary["splits"]["validation"]["candidate_tracks"] == 7_977
    assert summary["splits"]["test"]["candidate_tracks"] == 8_507
    assert all(
        value == 0
        for split, overlaps in summary["split_artist_overlap"].items()
        for other_split, value in overlaps.items()
        if split != other_split
    )


def test_register_uses_separate_metadata_license_and_unverified_defaults(audit):
    rows, _, _ = audit
    assert rows
    assert set(rows[0]) == set(REGISTER_FIELDS)
    assert rows[0]["metadata_license_value"] == "CC BY-NC-SA 4.0"
    assert rows[0]["source_metadata_file"] == "raw_30s_cleantags_50artists.tsv"
    assert rows[0]["license_identifier"] == ""
    assert rows[0]["license_url"] == ""
    assert rows[0]["track_page_url"] == ""
    assert rows[0]["license_family"] == "UNKNOWN"
    assert rows[0]["verification_status"] == "NOT_VERIFIED"
    assert rows[0]["human_review_required"] == "true"
    for field in (
        "download_status",
        "processing_status",
        "feature_extraction_status",
        "embedding_extraction_status",
        "training_status",
        "redistribution_status",
    ):
        assert rows[0][field] == "NOT_VERIFIED"
    assert rows[0]["commercial_use_status"] == "VERIFIED_PROHIBITED"


def test_csv_generation_is_deterministic(audit, tmp_path: Path):
    rows, _, _ = audit
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"
    write_register(rows[:25], first)
    write_register(rows[:25], second)
    assert first.read_bytes() == second.read_bytes()
    with first.open("r", encoding="utf-8", newline="") as stream:
        parsed = list(csv.DictReader(stream))
    assert len(parsed) == 25
    assert parsed[0]["verification_status"] == "NOT_VERIFIED"


def test_report_eligible_columns_are_not_candidate_counts(audit, tmp_path: Path):
    _, summary, manifest_results = audit
    _render_reports(
        summary,
        manifest_results,
        tmp_path,
        tmp_path / "visualizations",
        tmp_path / "track_license_review.csv",
        "test",
    )
    report = (tmp_path / "stage12_track_level_rights_audit.md").read_text(
        encoding="utf-8"
    )
    electronic = next(
        line for line in report.splitlines() if line.startswith("| Electronic |")
    )
    assert [cell.strip() for cell in electronic.strip("|").split("|")] == [
        "Electronic",
        "16,480",
        "1,546",
        "0",
        "0",
        "0 / 0",
        "0",
        "16,480",
        "16,480",
        "52.95%",
        "0.00319",
    ]
    train_electronic = next(
        line
        for line in report.splitlines()
        if line.startswith("| Train | Electronic |")
    )
    assert [cell.strip() for cell in train_electronic.strip("|").split("|")] == [
        "Train",
        "Electronic",
        "10,034",
        "932",
        "0",
        "0",
    ]


def test_candidate_builder_rejects_artist_overlap():
    source = [
        Track("track_1", "artist_1", 60.0, frozenset({"genre---rock"})),
        Track("track_2", "artist_1", 60.0, frozenset({"genre---pop"})),
    ]
    with pytest.raises(ValueError, match="Artist IDs overlap"):
        build_register(
            source,
            {
                "train": [source[0]],
                "validation": [source[1]],
                "test": [],
            },
        )


def test_existing_acquired_metadata_remains_manifest_verified():
    files = verify_manifest(DATASET_ROOT)
    assert len(files) == 4
    source = read_tracks(files["raw_30s_cleantags_50artists.tsv"]["path"])
    assert len(source) == 55_609
    assert len({track.track_id for track in source}) == len(source)
    assert all(track.artist_id for track in source)
