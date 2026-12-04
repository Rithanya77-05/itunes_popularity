"""Build deterministic, provenance-preserving insights from extracted features."""

from __future__ import annotations

import math
from collections.abc import Mapping
from numbers import Real
from typing import Literal

from artistpulse.api.schemas import (
    AudioInsights,
    InsightMeasurement,
    InsightSection,
    UnsupportedCapability,
)

INSIGHT_SCHEMA_VERSION = "artistpulse.audio-insights/1.0"
INSIGHT_RULESET_VERSION = "artistpulse.feature-insights/1.0"

_STATISTICS = ("mean", "std")
_FEATURE_KEYS = tuple(
    [
        f"mfcc_{coefficient}_{statistic}"
        for coefficient in range(1, 14)
        for statistic in _STATISTICS
    ]
    + [
        f"chroma_{pitch_class}_{statistic}"
        for pitch_class in range(1, 13)
        for statistic in _STATISTICS
    ]
    + [
        f"{feature}_{statistic}"
        for feature in (
            "spectral_centroid",
            "spectral_bandwidth",
            "spectral_rolloff",
        )
        for statistic in _STATISTICS
    ]
    + [
        f"spectral_contrast_{band}_{statistic}"
        for band in range(1, 8)
        for statistic in _STATISTICS
    ]
    + ["rms_mean", "rms_std", "zcr_mean", "zcr_std", "tempo_bpm"]
)

_NON_NEGATIVE_FEATURES = {
    *(key for key in _FEATURE_KEYS if key.endswith("_std")),
    *(f"chroma_{index}_{stat}" for index in range(1, 13) for stat in _STATISTICS),
    "rms_mean",
    *(f"{name}_{stat}" for name in (
        "spectral_centroid",
        "spectral_bandwidth",
        "spectral_rolloff",
    ) for stat in _STATISTICS),
}

_UNSUPPORTED_CAPABILITIES = (
    (
        "genre_prediction",
        "No compatible genre model is available at this stage; this builder does "
        "not perform model inference.",
    ),
    (
        "instrument_recognition",
        "The extracted features do not identify instruments or separate audio sources.",
    ),
    (
        "key_chord_detection",
        "Mean chroma values are only a pitch-class distribution summary; no key or "
        "chord detector is implemented.",
    ),
    (
        "artist_identification",
        "No artist-identification model or verified reference data is available.",
    ),
    (
        "validated_mood_prediction",
        "Mood labels are not produced; no mood model or validated mood rules are "
        "available.",
    ),
    (
        "integrated_loudness_lufs",
        "Integrated LUFS is not calculated, and peak-normalized RMS cannot recover "
        "the recording's original absolute loudness.",
    ),
)


def _validated_features(features: Mapping[str, float]) -> dict[str, float]:
    if not isinstance(features, Mapping):
        raise TypeError("features must be a mapping of feature names to numbers.")

    missing = sorted(set(_FEATURE_KEYS).difference(features))
    if missing:
        raise ValueError(f"Missing required audio features: {', '.join(missing)}")

    values: dict[str, float] = {}
    for key in _FEATURE_KEYS:
        value = features[key]
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError(f"Feature '{key}' must be a real number.")
        numeric_value = float(value)
        if not math.isfinite(numeric_value):
            raise ValueError(f"Feature '{key}' must be finite.")
        values[key] = numeric_value

    for key in _NON_NEGATIVE_FEATURES:
        if values[key] < 0:
            raise ValueError(f"Feature '{key}' must be non-negative.")

    for key in ("zcr_mean", "zcr_std"):
        if not 0 <= values[key] <= 1:
            raise ValueError(f"Feature '{key}' must be between 0 and 1.")

    if values["tempo_bpm"] < 0:
        raise ValueError("Feature 'tempo_bpm' must be non-negative.")

    return values


def _measurement(
    measurement_id: str,
    label: str,
    value: float,
    unit: str | None,
    source_feature_keys: list[str],
    *,
    origin: Literal["extracted", "derived"] = "extracted",
    caveat: str | None = None,
) -> InsightMeasurement:
    return InsightMeasurement(
        measurement_id=measurement_id,
        label=label,
        value=value,
        unit=unit,
        origin=origin,
        source_feature_keys=source_feature_keys,
        caveat=caveat,
    )


def _chroma_entropy(chroma_means: list[float]) -> float | None:
    try:
        total = math.fsum(chroma_means)
    except OverflowError as exc:
        raise ValueError(
            "Chroma means cannot be normalized because their sum overflows."
        ) from exc

    if not math.isfinite(total):
        raise ValueError(
            "Chroma means cannot be normalized because their sum is not finite."
        )
    if total == 0:
        return None

    probabilities = [value / total for value in chroma_means]
    entropy_bits = -math.fsum(
        probability * math.log2(probability)
        for probability in probabilities
        if probability > 0
    )
    return entropy_bits / math.log2(len(chroma_means))


def build_audio_insights(features: Mapping[str, float]) -> AudioInsights:
    """Create reproducible insights without loading audio or re-extracting features."""
    values = _validated_features(features)
    sections = [
        InsightSection(
            category_id="rhythm",
            description=(
                "A global tempo estimate; no beat grid or tempo confidence is "
                "available."
            ),
            measurements=[
                _measurement(
                    "tempo_bpm",
                    "Estimated global tempo",
                    values["tempo_bpm"],
                    "BPM",
                    ["tempo_bpm"],
                    caveat="No beat grid or tempo confidence is available.",
                )
            ],
        ),
        InsightSection(
            category_id="energy",
            description=(
                "Relative frame-level RMS measurements from peak-normalized audio, "
                "not absolute loudness."
            ),
            measurements=[
                _measurement(
                    "rms_mean",
                    "Mean frame-level RMS",
                    values["rms_mean"],
                    "relative RMS amplitude",
                    ["rms_mean"],
                    caveat="Peak normalization makes this relative, not absolute loudness.",
                ),
                _measurement(
                    "rms_std",
                    "Frame-level RMS standard deviation",
                    values["rms_std"],
                    "relative RMS amplitude",
                    ["rms_std"],
                    caveat="Peak normalization makes this relative, not absolute loudness.",
                ),
            ],
        ),
        InsightSection(
            category_id="spectral_characteristics",
            description=(
                "Frequency-domain measurements; these do not identify instruments "
                "or genres."
            ),
            measurements=[
                _measurement(
                    f"{feature}_{statistic}",
                    f"{label} {statistic}",
                    values[f"{feature}_{statistic}"],
                    "Hz",
                    [f"{feature}_{statistic}"],
                )
                for feature, label in (
                    ("spectral_centroid", "Spectral centroid"),
                    ("spectral_bandwidth", "Spectral bandwidth"),
                    ("spectral_rolloff", "Spectral rolloff"),
                )
                for statistic in _STATISTICS
            ],
        ),
        InsightSection(
            category_id="spectral_contrast",
            description=(
                "Seven-band spectral contrast measurements; they do not identify "
                "instruments or genres."
            ),
            measurements=[
                _measurement(
                    f"spectral_contrast_{band}_{statistic}",
                    f"Spectral contrast band {band} {statistic}",
                    values[f"spectral_contrast_{band}_{statistic}"],
                    "dB",
                    [f"spectral_contrast_{band}_{statistic}"],
                )
                for band in range(1, 8)
                for statistic in _STATISTICS
            ],
        ),
    ]

    chroma_keys = [f"chroma_{index}_mean" for index in range(1, 13)]
    chroma_measurements = [
        _measurement(
            key,
            f"Chroma bin {index} mean",
            values[key],
            "relative chroma magnitude",
            [key],
        )
        for index, key in enumerate(chroma_keys, start=1)
    ]
    chroma_entropy = _chroma_entropy([values[key] for key in chroma_keys])
    unsupported = [
        UnsupportedCapability(capability_id=capability_id, reason=reason)
        for capability_id, reason in _UNSUPPORTED_CAPABILITIES
    ]
    if chroma_entropy is None:
        unsupported.append(
            UnsupportedCapability(
                capability_id="normalized_chroma_entropy",
                reason=(
                    "All chroma means sum to zero, so a normalized pitch-class "
                    "distribution and its entropy are undefined."
                ),
            )
        )
    else:
        chroma_measurements.append(
            _measurement(
                "normalized_chroma_entropy",
                "Normalized chroma distribution entropy",
                chroma_entropy,
                "normalized (0-1)",
                chroma_keys,
                origin="derived",
                caveat=(
                    "Describes the distribution of mean chroma bins; it is not key "
                    "certainty or a key/chord detection."
                ),
            )
        )

    sections.append(
        InsightSection(
            category_id="musical_signal_signature",
            description=(
                "Mean chroma values summarize a 12-bin pitch-class distribution; "
                "they do not detect key or chords."
            ),
            measurements=chroma_measurements,
        )
    )

    return AudioInsights(
        schema_version=INSIGHT_SCHEMA_VERSION,
        ruleset_version=INSIGHT_RULESET_VERSION,
        sections=sections,
        unsupported_capabilities=unsupported,
    )
