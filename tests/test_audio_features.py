"""Unit tests for audio feature extraction, aggregation, and Parquet/CSV export."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from artistpulse.features.audio_features import extract_segment_features
from artistpulse.features.feature_aggregation import aggregate_segment_features


def _synthetic_signal(sr: int = 22050, duration_s: float = 3.0) -> np.ndarray:
    t = np.linspace(0.0, duration_s, int(sr * duration_s), endpoint=False, dtype=np.float32)
    sig = 0.5 * np.sin(2.0 * np.pi * 440.0 * t) + 0.25 * np.sin(2.0 * np.pi * 880.0 * t)
    return sig.astype(np.float32)


def test_extract_segment_features_dimensions_and_reproducibility() -> None:
    sig = _synthetic_signal()
    feats_1 = extract_segment_features(sig, sample_rate=22050, n_mfcc=13, n_chroma=12)
    feats_2 = extract_segment_features(sig, sample_rate=22050, n_mfcc=13, n_chroma=12)

    assert len(feats_1) == 75
    assert feats_1 == feats_2
    assert all(np.isfinite(v) for v in feats_1.values())
    assert "mfcc_1_mean" in feats_1 and "chroma_12_std" in feats_1 and "tempo_bpm" in feats_1


def test_extract_segment_features_rejects_nan() -> None:
    bad = np.array([0.1, np.inf, 0.2], dtype=np.float32)
    with pytest.raises(ValueError):
        extract_segment_features(bad)


def test_aggregate_segment_features_and_parquet_roundtrip(tmp_path) -> None:
    sig = _synthetic_signal()
    f1 = extract_segment_features(sig[:22050])
    f2 = extract_segment_features(sig[22050:44100])
    agg = aggregate_segment_features([f1, f2])
    assert len(agg) == len(f1)
    assert np.isclose(agg["rms_mean"], 0.5 * (f1["rms_mean"] + f2["rms_mean"]))

    df = pd.DataFrame([{"track_id": 1, "genre_top": "Rock", **agg}])
    pq_path = tmp_path / "features.parquet"
    df.to_parquet(pq_path, index=False)
    loaded = pd.read_parquet(pq_path)
    assert loaded.shape == df.shape
    assert list(loaded.columns) == list(df.columns)
