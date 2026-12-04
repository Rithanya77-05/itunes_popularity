"""Configurable audio segmentation for whole-track or fixed-window analysis."""

from __future__ import annotations

import numpy as np


def segment_waveform(
    waveform: np.ndarray,
    sample_rate: int,
    mode: str = "whole_track",
    segment_duration_sec: float = 10.0,
) -> list[np.ndarray]:
    """Split a 1D waveform into whole-track or non-overlapping fixed-length segments."""
    if mode == "whole_track":
        return [waveform]

    if mode == "fixed_segments":
        seg_samples = int(round(segment_duration_sec * sample_rate))
        if seg_samples <= 0:
            raise ValueError("segment_duration_sec must be positive.")
        if waveform.shape[0] <= seg_samples:
            return [waveform]
        segments: list[np.ndarray] = []
        for start in range(0, waveform.shape[0], seg_samples):
            chunk = waveform[start : start + seg_samples]
            # Keep final segment only if it is at least half the target window
            if chunk.shape[0] >= seg_samples // 2:
                segments.append(chunk)
        return segments or [waveform]

    raise ValueError(f"Unsupported segmentation mode: {mode}")
