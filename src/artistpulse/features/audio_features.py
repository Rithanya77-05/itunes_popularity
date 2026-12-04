"""Track/segment-level audio feature extraction using Librosa and NumPy."""

from __future__ import annotations

import librosa
import numpy as np


def _summarize_2d(matrix: np.ndarray, prefix: str) -> dict[str, float]:
    """Compute per-row mean and std for a (n_bands, n_frames) feature matrix."""
    means = np.mean(matrix, axis=1)
    stds = np.std(matrix, axis=1)
    out: dict[str, float] = {}
    for idx in range(matrix.shape[0]):
        band = idx + 1
        out[f"{prefix}_{band}_mean"] = float(means[idx])
        out[f"{prefix}_{band}_std"] = float(stds[idx])
    return out


def _summarize_1d(arr: np.ndarray, prefix: str) -> dict[str, float]:
    """Compute mean and std for a (1, n_frames) or 1D feature array."""
    flat = np.ravel(arr)
    return {
        f"{prefix}_mean": float(np.mean(flat)),
        f"{prefix}_std": float(np.std(flat)),
    }


def extract_segment_features(
    waveform: np.ndarray,
    sample_rate: int = 22050,
    n_mfcc: int = 13,
    n_chroma: int = 12,
    n_fft: int = 2048,
    hop_length: int = 512,
) -> dict[str, float]:
    """Extract fixed-length spectral, rhythmic, energy, MFCC, and chroma features."""
    if waveform.ndim != 1 or waveform.size == 0:
        raise ValueError("Input waveform must be a non-empty 1D array.")
    if not np.all(np.isfinite(waveform)):
        raise ValueError("Input waveform contains NaN or Inf.")

    # Precompute STFT magnitude once to avoid redundant FFTs across features
    stft_mag = np.abs(librosa.stft(waveform, n_fft=n_fft, hop_length=hop_length))

    features: dict[str, float] = {}

    # 1. MFCC (13 coefficients -> 26 features)
    mel_spec = librosa.feature.melspectrogram(S=stft_mag**2, sr=sample_rate, n_fft=n_fft, hop_length=hop_length)
    mfcc = librosa.feature.mfcc(S=librosa.power_to_db(mel_spec + 1e-10), n_mfcc=n_mfcc)
    features.update(_summarize_2d(mfcc, "mfcc"))

    # 2. Chroma STFT (12 pitch classes -> 24 features)
    chroma = librosa.feature.chroma_stft(S=stft_mag**2, sr=sample_rate, n_chroma=n_chroma, n_fft=n_fft, hop_length=hop_length)
    features.update(_summarize_2d(chroma, "chroma"))

    # 3. Spectral features (centroid, bandwidth, rolloff, contrast)
    centroid = librosa.feature.spectral_centroid(S=stft_mag, sr=sample_rate)
    bandwidth = librosa.feature.spectral_bandwidth(S=stft_mag, sr=sample_rate)
    rolloff = librosa.feature.spectral_rolloff(S=stft_mag, sr=sample_rate)
    contrast = librosa.feature.spectral_contrast(S=stft_mag, sr=sample_rate, n_bands=6)

    features.update(_summarize_1d(centroid, "spectral_centroid"))
    features.update(_summarize_1d(bandwidth, "spectral_bandwidth"))
    features.update(_summarize_1d(rolloff, "spectral_rolloff"))
    features.update(_summarize_2d(contrast, "spectral_contrast"))

    # 4. Energy & Temporal features (RMS, ZCR, Tempo)
    rms = librosa.feature.rms(S=stft_mag)
    zcr = librosa.feature.zero_crossing_rate(waveform, frame_length=n_fft, hop_length=hop_length)
    tempo_arr = librosa.feature.tempo(y=waveform, sr=sample_rate, hop_length=hop_length)
    tempo_val = float(np.ravel(tempo_arr)[0]) if np.size(tempo_arr) > 0 else 0.0

    features.update(_summarize_1d(rms, "rms"))
    features.update(_summarize_1d(zcr, "zcr"))
    features["tempo_bpm"] = tempo_val

    for key, val in features.items():
        if not np.isfinite(val):
            raise ValueError(f"Non-finite feature value for '{key}': {val}")

    return features
