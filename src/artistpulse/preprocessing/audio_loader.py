"""Audio loading with Librosa and portable FFmpeg fallback."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import librosa
import numpy as np

from artistpulse.utils.ffmpeg import configure_ffmpeg


@dataclass(frozen=True)
class LoadedAudio:
    """Container for a validated mono floating-point audio waveform."""

    waveform: np.ndarray
    sample_rate: int
    duration_sec: float


def load_audio(
    file_path: Path | str,
    target_sr: int = 22050,
    mono: bool = True,
    max_duration_sec: float | None = None,
) -> LoadedAudio:
    """Load an audio file as a float32 mono waveform resampled to target_sr."""
    if max_duration_sec is not None and (
        not np.isfinite(max_duration_sec) or max_duration_sec <= 0
    ):
        raise ValueError("max_duration_sec must be a positive finite number.")
    configure_ffmpeg()
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file not found: {path}")
    if path.stat().st_size == 0:
        raise ValueError(f"Audio file is empty (0 bytes): {path}")

    waveform, sr = librosa.load(
        str(path),
        sr=target_sr,
        mono=mono,
        dtype=np.float32,
        duration=max_duration_sec,
    )
    if waveform.ndim > 1:
        waveform = np.mean(waveform, axis=0, dtype=np.float32)

    if waveform.size == 0:
        raise ValueError(f"Decoded waveform is empty: {path}")
    if not np.all(np.isfinite(waveform)):
        raise ValueError(f"Decoded waveform contains NaN or Inf values: {path}")

    duration_sec = float(waveform.shape[0] / sr)
    return LoadedAudio(waveform=waveform, sample_rate=int(sr), duration_sec=duration_sec)
