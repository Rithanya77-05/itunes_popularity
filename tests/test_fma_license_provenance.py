"""Focused tests for Stage 1.5.1 FMA license provenance evidence."""

from __future__ import annotations

from pathlib import Path

from artistpulse.data.fma_license_provenance import (
    build_evidence_register,
)
from artistpulse.data.fma_license_recovery import normalize_license


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_normalization_does_not_invent_versions() -> None:
    assert normalize_license("CC0 1.0 Universal") == ("CC0", "1.0")
    assert normalize_license("Public Domain") == ("PUBLIC_DOMAIN_CLAIM", "")
    assert normalize_license("Attribution") == ("CC BY", "")
    assert normalize_license("Attribution-ShareAlike") == ("CC BY-SA", "")
    assert normalize_license("Attribution-NonCommercial-NoDerivatives 4.0 International") == ("CC BY-NC-ND", "4.0")


def test_evidence_register_reconciles_and_preserves_raw() -> None:
    evidence = build_evidence_register(PROJECT_ROOT)
    assert len(evidence) == 2997
    assert evidence["track_id"].is_unique
    assert evidence["metadata_declaration_status"].eq("OFFICIAL_FMA_METADATA_DECLARATION").sum() == 2997
    assert evidence["track_page_evidence_status"].eq("NOT_CHECKED").sum() == 2997
    assert evidence["rights_holder_authority_status"].eq("NOT_INDEPENDENTLY_VERIFIED").sum() == 2997
    assert int(evidence["pool_a_metadata_candidate"].sum()) == 277
    assert int(evidence["pool_b_metadata_candidate"].sum()) == 202
    assert int(evidence["raw_license"].str.contains("CC0", regex=False).sum()) == 1
    assert int(evidence["raw_license"].eq("Public Domain").sum()) == 4
