"""Focused tests for conservative FMA track-license recovery."""

from __future__ import annotations

from pathlib import Path

from artistpulse.data.fma_license_recovery import (
    REGISTER_FIELDS,
    build_register,
    classify_track,
    normalize_license,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_normalized_license_classification() -> None:
    assert normalize_license("CC0 1.0 Universal") == ("CC0", "1.0")
    assert normalize_license("Attribution 3.0 United States") == ("CC BY", "3.0")
    assert normalize_license("Attribution-ShareAlike 3.0 International") == ("CC BY-SA", "3.0")
    assert normalize_license("Attribution-NonCommercial 3.0 International") == ("CC BY-NC", "3.0")
    assert normalize_license("Attribution-NoDerivatives 4.0 International") == ("CC BY-ND", "4.0")
    assert normalize_license("Attribution-NonCommercial-NoDerivatives 4.0 International") == ("CC BY-NC-ND", "4.0")
    assert normalize_license("") == ("MISSING_LICENSE", "")
    assert normalize_license(None) == ("MISSING_LICENSE", "")


def test_primary_category_never_promotes_from_label_only() -> None:
    assert classify_track("CC0 1.0 Universal") == "UNVERIFIABLE"
    assert classify_track("Attribution 4.0 International") == "UNVERIFIABLE"
    assert classify_track("Attribution-ShareAlike 4.0 International") == "UNVERIFIABLE"
    assert classify_track("Attribution-NonCommercial 4.0 International") == "CC_NC_RESTRICTED"
    assert classify_track("Attribution-NoDerivatives 4.0 International") == "CC_ND_RESTRICTED"
    assert classify_track("") == "MISSING_LICENSE"
    assert classify_track("Free Music Philosophy") == "OTHER_LICENSE"


def test_real_fma_selected_register_is_conservative() -> None:
    register, summary = build_register(PROJECT_ROOT)

    assert len(register) == 2997
    assert register["track_id"].is_unique
    assert set(register.columns) == set(REGISTER_FIELDS)
    assert int((register["verification_status"] == "CC_BY_VERIFIED").sum()) == 0
    assert int((register["verification_status"] == "CC_BY_SA_VERIFIED").sum()) == 0
    assert int((register["verification_status"] == "CC0_VERIFIED").sum()) == 0
    assert int((register["verification_status"] == "PUBLIC_DOMAIN_VERIFIED").sum()) == 0
    assert int((register["verification_status"] == "MISSING_LICENSE").sum()) == 0
    assert int(register["verification_status"].eq("UNVERIFIABLE").sum()) == 2997
    assert set(summary["genre"]) == {
        "Electronic",
        "Experimental",
        "Folk",
        "Hip-Hop",
        "Instrumental",
        "International",
        "Pop",
        "Rock",
    }
