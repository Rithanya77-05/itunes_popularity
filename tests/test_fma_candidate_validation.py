"""Tests for independent Stage 1.5.2 FMA candidate validation."""

from __future__ import annotations

from pathlib import Path

from artistpulse.data.fma_candidate_validation import (
    build_validation_register,
    independent_classify,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_cc0_pd_by_and_sa_are_distinct() -> None:
    assert independent_classify("CC0 1.0 Universal") == ("CC0", "1.0", "CC0")
    assert independent_classify("Public Domain") == ("PUBLIC_DOMAIN_GENERIC", "", "PUBLIC_DOMAIN_GENERIC")
    assert independent_classify("Attribution 3.0 International") == ("CC BY", "3.0", "BY")
    assert independent_classify("Attribution-ShareAlike 3.0 International") == ("CC BY-SA", "3.0", "SA")


def test_nc_nd_and_unknown_are_excluded() -> None:
    assert independent_classify("Attribution-NonCommercial 4.0 International")[0] == "CC BY-NC"
    assert independent_classify("Attribution-NoDerivatives 4.0 International")[0] == "CC BY-ND"
    assert independent_classify("Unrecognized Future License")[0] == "UNKNOWN"


def test_validation_reconciles_source_and_pools() -> None:
    validation = build_validation_register(PROJECT_ROOT)
    assert len(validation) == 2997
    assert validation["track_id"].is_unique
    assert int(validation["candidate_pool_a_membership"].sum()) == 273
    assert int(validation["candidate_pool_b_membership"].sum()) == 198
    assert int(validation["independent_normalized_family"].eq("PUBLIC_DOMAIN_GENERIC").sum()) == 4
    assert int(validation["independent_normalized_family"].eq("CC0").sum()) == 1
    assert int(validation["raw_license"].eq("Public Domain").sum()) == 4
