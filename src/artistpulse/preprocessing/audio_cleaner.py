"""Waveform validation, duration policy handling, and normalization."""

from __future__ import annotations

import numpy as np


def validate_waveform(
    waveform: np.ndarray,
    sample_rate: int,
    min_duration_sec: float = 1.0,
) -> None:
    """Validate waveform shape, finiteness, non-silence, and minimum duration."""
    if waveform.ndim != 1:
        raise ValueError(f"Expected 1D mono waveform, got shape {waveform.shape}")
    if waveform.size == 0:
        raise ValueError("Waveform is empty.")
    if not np.all(np.isfinite(waveform)):
        raise ValueError("Waveform contains NaN or Inf values.")
    duration_sec = waveform.shape[0] / float(sample_rate)
    if duration_sec < min_duration_sec:
        raise ValueError(
            f"Track duration {duration_sec:.2f}s is below minimum policy {min_duration_sec:.2f}s."
        )
    if float(np.max(np.abs(waveform))) == 0.0:
        raise ValueError("Waveform is completely silent (all zeros).")


def apply_duration_policy(
    waveform: np.ndarray,
    sample_rate: int,
    max_duration_sec: float | None = 30.0,
    min_duration_sec: float = 1.0,
) -> np.ndarray:
    """Enforce minimum duration and cap unexpectedly long tracks without blind padding."""
    validate_waveform(waveform, sample_rate, min_duration_sec=min_duration_sec)
    if max_duration_sec is not None:
        max_samples = int(round(max_duration_sec * sample_rate))
        if waveform.shape[0] > max_samples:
            return waveform[:max_samples]
    return waveform


def normalize_waveform(waveform: np.ndarray, mode: str = "peak") -> np.ndarray:
    """Normalize waveform amplitude deterministically (peak, rms, or none)."""
    if mode == "none":
        return waveform.astype(np.float32, copy=False)
    if mode == "peak":
        peak = float(np.max(np.abs(waveform)))
        if peak <= 0.0:
            raise ValueError("Cannot peak-normalize an all-zero waveform.")
        return (waveform / peak).astype(np.float32)
    if mode == "rms":
        rms = float(np.sqrt(np.mean(np.square(waveform, dtype=np.float64))))
        if rms <= 0.0:
            raise ValueError("Cannot RMS-normalize an all-zero waveform.")
        target_rms = 0.1
        scaled = waveform * (target_rms / rms)
        return np.clip(scaled, -1.0, 1.0).astype(np.float32)
    raise ValueError(f"Unsupported normalization mode: {mode}")
