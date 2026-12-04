"""Segment-to-track feature aggregation and end-to-end track feature extraction."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from artistpulse.features.audio_features import extract_segment_features
from artistpulse.preprocessing.audio_cleaner import (
    apply_duration_policy,
    normalize_waveform,
)
from artistpulse.preprocessing.audio_loader import load_audio
from artistpulse.preprocessing.segmentation import segment_waveform


def aggregate_segment_features(segment_features: list[dict[str, float]]) -> dict[str, float]:
    """Aggregate one or more segment feature dicts into a single track-level dict."""
    if not segment_features:
        raise ValueError("segment_features must not be empty.")
    if len(segment_features) == 1:
        return dict(segment_features[0])

    keys = list(segment_features[0].keys())
    aggregated: dict[str, float] = {}
    for key in keys:
        vals = [seg[key] for seg in segment_features]
        aggregated[key] = float(np.mean(vals))
    return aggregated


def extract_track_features(
    track_id: int,
    file_path: Path | str,
    genre_top: str,
    audio_cfg: dict[str, Any],
    features_cfg: dict[str, Any],
) -> dict[str, Any]:
    """Load, clean, segment, and extract fixed-length features for a single track."""
    base_record: dict[str, Any] = {
        "track_id": int(track_id),
        "genre_top": str(genre_top),
        "extraction_status": "failed",
        "error_message": "",
    }
    try:
        loaded = load_audio(
            file_path=file_path,
            target_sr=int(audio_cfg["sample_rate"]),
            mono=bool(audio_cfg["mono"]),
        )
        cleaned = apply_duration_policy(
            waveform=loaded.waveform,
            sample_rate=loaded.sample_rate,
            max_duration_sec=float(audio_cfg["clip_duration_sec"]),
            min_duration_sec=float(audio_cfg.get("min_valid_duration_sec", 1.0)),
        )
        normalized = normalize_waveform(
            waveform=cleaned,
            mode=str(audio_cfg.get("normalization", "peak")),
        )
        segments = segment_waveform(
            waveform=normalized,
            sample_rate=loaded.sample_rate,
            mode=str(audio_cfg.get("segmentation_mode", "whole_track")),
            segment_duration_sec=float(audio_cfg.get("segment_duration_sec", 10.0)),
        )
        seg_feats = [
            extract_segment_features(
                waveform=seg,
                sample_rate=loaded.sample_rate,
                n_mfcc=int(features_cfg["n_mfcc"]),
                n_chroma=int(features_cfg["n_chroma"]),
                n_fft=int(features_cfg["n_fft"]),
                hop_length=int(features_cfg["hop_length"]),
            )
            for seg in segments
        ]
        track_feats = aggregate_segment_features(seg_feats)
        base_record["extraction_status"] = "success"
        base_record.update(track_feats)
        return base_record
    except Exception as exc:
        base_record["error_message"] = str(exc)[:300]
        return base_record
