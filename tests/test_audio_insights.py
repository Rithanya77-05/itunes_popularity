"""Tests for deterministic feature-to-insight mapping and validation."""

from __future__ import annotations

from copy import deepcopy

import pytest
from pydantic import ValidationError

from artistpulse.analysis.insights import (
    INSIGHT_RULESET_VERSION,
    INSIGHT_SCHEMA_VERSION,
    build_audio_insights,
)
from artistpulse.api.schemas import InsightMeasurement, RuleObservation


def _synthetic_features() -> dict[str, float]:
    features = {
        f"mfcc_{coefficient}_{statistic}": (
            -0.5 if statistic == "mean" else 0.2
        )
        for coefficient in range(1, 14)
        for statistic in ("mean", "std")
    }
    features.update(
        {
            f"chroma_{index}_{statistic}": (
                1.0 / 12 if statistic == "mean" else 0.1
            )
            for index in range(1, 13)
            for statistic in ("mean", "std")
        }
    )
    features.update(
        {
            f"{name}_{statistic}": (
                1000.0 if name == "spectral_centroid" and statistic == "mean"
                else 0.2 if statistic == "std"
                else 400.0
            )
            for name in (
                "spectral_centroid",
                "spectral_bandwidth",
                "spectral_rolloff",
            )
            for statistic in ("mean", "std")
        }
    )
    features.update(
        {
            f"spectral_contrast_{band}_{statistic}": (
                -2.0 if statistic == "mean" else 0.5
            )
            for band in range(1, 8)
            for statistic in ("mean", "std")
        }
    )
    features.update(
        {
            "rms_mean": 0.3,
            "rms_std": 0.1,
            "zcr_mean": 0.2,
            "zcr_std": 0.05,
            "tempo_bpm": 120.0,
        }
    )
    assert len(features) == 75
    return features


def _measurements_by_id(result):
    return {
        measurement.measurement_id: measurement
        for section in result.sections
        for measurement in section.measurements
    }


def test_measurements_preserve_source_keys_units_and_origins() -> None:
    result = build_audio_insights(_synthetic_features())
    measurements = _measurements_by_id(result)

    expected_keys = {
        "tempo_bpm": ["tempo_bpm"],
        "rms_mean": ["rms_mean"],
        "rms_std": ["rms_std"],
    }
    for feature in (
        "spectral_centroid",
        "spectral_bandwidth",
        "spectral_rolloff",
    ):
        for statistic in ("mean", "std"):
            key = f"{feature}_{statistic}"
            expected_keys[key] = [key]
    for band in range(1, 8):
        for statistic in ("mean", "std"):
            key = f"spectral_contrast_{band}_{statistic}"
            expected_keys[key] = [key]
    for index in range(1, 13):
        key = f"chroma_{index}_mean"
        expected_keys[key] = [key]
    chroma_keys = [f"chroma_{index}_mean" for index in range(1, 13)]
    expected_keys["normalized_chroma_entropy"] = chroma_keys

    assert set(measurements) == set(expected_keys)
    assert {
        key: measurement.source_feature_keys
        for key, measurement in measurements.items()
    } == expected_keys
    expected_units = {
        "tempo_bpm": "BPM",
        "rms_mean": "relative RMS amplitude",
        "rms_std": "relative RMS amplitude",
        **{
            f"{feature}_{statistic}": "Hz"
            for feature in (
                "spectral_centroid",
                "spectral_bandwidth",
                "spectral_rolloff",
            )
            for statistic in ("mean", "std")
        },
        **{
            f"spectral_contrast_{band}_{statistic}": "dB"
            for band in range(1, 8)
            for statistic in ("mean", "std")
        },
        **{
            f"chroma_{index}_mean": "relative chroma magnitude"
            for index in range(1, 13)
        },
        "normalized_chroma_entropy": "normalized (0-1)",
    }
    assert {key: item.unit for key, item in measurements.items()} == expected_units
    assert all(
        item.origin == (
            "derived" if key == "normalized_chroma_entropy" else "extracted"
        )
        for key, item in measurements.items()
    )
    assert "peak normalization" in measurements["rms_mean"].caveat.lower()
    assert "no beat grid" in measurements["tempo_bpm"].caveat.lower()
    assert len(measurements) < 75


def test_builder_is_deterministic_and_does_not_mutate_input() -> None:
    features = _synthetic_features()
    original = deepcopy(features)

    first = build_audio_insights(features)
    second = build_audio_insights(features)

    assert first.model_dump() == second.model_dump()
    assert features == original


def test_missing_feature_is_reported() -> None:
    features = _synthetic_features()
    del features["tempo_bpm"]

    with pytest.raises(ValueError, match="tempo_bpm"):
        build_audio_insights(features)


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_feature_is_rejected(bad_value: float) -> None:
    features = _synthetic_features()
    features["mfcc_1_mean"] = bad_value

    with pytest.raises(ValueError, match="mfcc_1_mean.*finite"):
        build_audio_insights(features)


def test_legitimate_negative_mfcc_and_spectral_contrast_means_are_allowed() -> None:
    features = _synthetic_features()
    features["mfcc_1_mean"] = -30.0
    features["spectral_contrast_1_mean"] = -4.0

    result = build_audio_insights(features)

    assert result.sections


@pytest.mark.parametrize(
    ("feature_key", "bad_value"),
    [
        ("chroma_1_mean", -0.1),
        ("rms_mean", -0.1),
        ("mfcc_1_std", -0.1),
        ("spectral_contrast_1_std", -0.1),
        ("spectral_centroid_mean", -1.0),
        ("zcr_mean", 1.1),
        ("tempo_bpm", -1.0),
    ],
)
def test_feature_specific_invalid_domains_are_rejected(
    feature_key: str, bad_value: float
) -> None:
    features = _synthetic_features()
    features[feature_key] = bad_value

    with pytest.raises(ValueError, match=feature_key):
        build_audio_insights(features)


def test_zero_sum_chroma_is_explicitly_unsupported_without_fake_entropy() -> None:
    features = _synthetic_features()
    for index in range(1, 13):
        features[f"chroma_{index}_mean"] = 0.0

    result = build_audio_insights(features)
    measurements = _measurements_by_id(result)
    unsupported = {
        capability.capability_id: capability.reason
        for capability in result.unsupported_capabilities
    }

    assert all(f"chroma_{index}_mean" in measurements for index in range(1, 13))
    assert "normalized_chroma_entropy" not in measurements
    assert "sum to zero" in unsupported["normalized_chroma_entropy"]


def test_single_dominant_chroma_bin_has_zero_normalized_entropy() -> None:
    features = _synthetic_features()
    for index in range(1, 13):
        features[f"chroma_{index}_mean"] = 0.0
    features["chroma_4_mean"] = 1.0

    result = build_audio_insights(features)

    assert _measurements_by_id(result)["normalized_chroma_entropy"].value == 0.0


def test_even_chroma_distribution_has_maximum_normalized_entropy() -> None:
    features = _synthetic_features()
    for index in range(1, 13):
        features[f"chroma_{index}_mean"] = 2.0

    result = build_audio_insights(features)

    assert _measurements_by_id(result)["normalized_chroma_entropy"].value == pytest.approx(
        1.0
    )


def test_chroma_distribution_that_overflows_cannot_be_normalized() -> None:
    features = _synthetic_features()
    for index in range(1, 13):
        features[f"chroma_{index}_mean"] = 1e308

    with pytest.raises(ValueError, match="cannot be normalized"):
        build_audio_insights(features)


def test_no_mood_labels_or_probabilities_and_capabilities_are_explicit() -> None:
    result = build_audio_insights(_synthetic_features())
    unsupported = {
        capability.capability_id
        for capability in result.unsupported_capabilities
    }

    assert {
        "genre_prediction",
        "instrument_recognition",
        "key_chord_detection",
        "artist_identification",
        "validated_mood_prediction",
        "integrated_loudness_lufs",
    } <= unsupported
    assert all(item.reason for item in result.unsupported_capabilities)
    assert all(not section.observations for section in result.sections)
    assert all(
        "mood" not in measurement.measurement_id
        for section in result.sections
        for measurement in section.measurements
    )
    assert all(
        field not in result.model_dump()
        for field in ("confidence", "probability")
    )


def test_schema_and_ruleset_versions_are_distinct() -> None:
    result = build_audio_insights(_synthetic_features())

    assert result.schema_version == INSIGHT_SCHEMA_VERSION
    assert result.ruleset_version == INSIGHT_RULESET_VERSION
    assert result.schema_version != result.ruleset_version


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), float("-inf")])
def test_measurement_schema_rejects_non_finite_values(bad_value: float) -> None:
    with pytest.raises(ValidationError):
        InsightMeasurement(
            measurement_id="bad",
            label="Bad value",
            value=bad_value,
            origin="extracted",
            source_feature_keys=["rms_mean"],
        )


def test_response_models_validate_origins() -> None:
    with pytest.raises(ValidationError):
        InsightMeasurement(
            measurement_id="bad",
            label="Bad origin",
            value=1.0,
            origin="rule_based",
            source_feature_keys=["rms_mean"],
        )
    with pytest.raises(ValidationError):
        RuleObservation(
            rule_id="bad",
            text="Not a valid origin",
            origin="extracted",
            ruleset_version=INSIGHT_RULESET_VERSION,
            evidence_feature_keys=["tempo_bpm"],
            caveat="Test only.",
        )
