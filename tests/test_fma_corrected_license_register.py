"""Tests for the corrected additive Stage 1.5.3 FMA license register."""

from pathlib import Path

from artistpulse.data.fma_corrected_license_register import (
    build_corrected_register,
    classify_license,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_cc0_and_public_domain_are_distinct() -> None:
    assert classify_license("CC0 1.0 Universal")[0:2] == ("CC0", "1.0")
    assert classify_license("Public Domain")[0:2] == ("GENERIC_PUBLIC_DOMAIN_CLAIM", "")
    assert classify_license("Public Domain Mark 1.0")[0:2] == ("PUBLIC_DOMAIN_MARK", "1.0")


def test_by_sa_nc_nd_and_unknown() -> None:
    assert classify_license("Attribution 3.0 International")[0] == "CC_BY"
    assert classify_license("Attribution-ShareAlike 3.0 International")[0] == "CC_BY_SA"
    assert classify_license("Attribution-NonCommercial 4.0 International")[0] == "NC_RESTRICTED"
    assert classify_license("Attribution-NoDerivatives 4.0 International")[0] == "ND_RESTRICTED"
    assert classify_license("Attribution-NonCommercial-NoDerivatives 4.0 International")[0] == "ND_RESTRICTED"
    assert classify_license("Noncommercial Sampling Plus")[0] == "OTHER_OR_CUSTOM"
    assert classify_license("Music Sharing")[0] == "OTHER_OR_CUSTOM"
    assert classify_license("Unknown Future License")[0] == "UNKNOWN_OR_UNVERIFIABLE"


def test_no_invented_version() -> None:
    assert classify_license("Attribution")[1] == ""
    assert classify_license("Attribution-ShareAlike")[1] == ""
    assert classify_license("Public Domain")[1] == ""


def test_corrected_register_reconciliation() -> None:
    register = build_corrected_register(PROJECT_ROOT)
    assert len(register) == 2997
    assert register["track_id"].is_unique
    assert int(register["pool_a_candidate"].sum()) == 273
    assert int(register["pool_b_candidate"].sum()) == 198
    assert int(register["normalized_license_family"].eq("CC0").sum()) == 1
    assert int(register["normalized_license_family"].eq("GENERIC_PUBLIC_DOMAIN_CLAIM").sum()) == 4
    assert int(register["raw_license_value"].eq("Public Domain").sum()) == 4
