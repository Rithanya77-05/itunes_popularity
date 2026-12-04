"""Unit tests for audio loading, cleaning, normalization, and segmentation."""

from __future__ import annotations

import math
import hashlib
import struct
import subprocess
import wave
from pathlib import Path

import numpy as np
import pytest

from artistpulse.preprocessing.audio_cleaner import (
    apply_duration_policy,
    normalize_waveform,
    validate_waveform,
)
from artistpulse.preprocessing.audio_loader import load_audio
from artistpulse.preprocessing.segmentation import segment_waveform
from artistpulse.utils.ffmpeg import configure_ffmpeg


def _write_stereo_wav(path: Path, sr: int = 44100, duration_s: float = 2.0) -> None:
    n = int(sr * duration_s)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n):
            l_val = int(0.5 * 32767 * math.sin(2.0 * math.pi * 440.0 * i / sr))
            r_val = int(0.25 * 32767 * math.sin(2.0 * math.pi * 880.0 * i / sr))
            frames.extend(struct.pack("<hh", l_val, r_val))
        wf.writeframes(bytes(frames))


def test_load_audio_converts_stereo_and_resamples(tmp_path: Path) -> None:
    wav_path = tmp_path / "stereo.wav"
    _write_stereo_wav(wav_path, sr=44100, duration_s=2.0)

    loaded = load_audio(wav_path, target_sr=22050, mono=True)
    assert loaded.sample_rate == 22050
    assert loaded.waveform.ndim == 1
    assert loaded.waveform.dtype == np.float32
    assert abs(loaded.duration_sec - 2.0) < 0.05


def test_load_audio_can_cap_decoded_duration(tmp_path: Path) -> None:
    wav_path = tmp_path / "long.wav"
    _write_stereo_wav(wav_path, sr=44100, duration_s=2.0)

    loaded = load_audio(wav_path, target_sr=22050, max_duration_sec=0.75)

    assert loaded.sample_rate == 22050
    assert abs(loaded.duration_sec - 0.75) < 0.03


def test_load_audio_rejects_invalid_duration_cap(tmp_path: Path) -> None:
    wav_path = tmp_path / "audio.wav"
    _write_stereo_wav(wav_path, sr=44100, duration_s=2.0)

    with pytest.raises(ValueError, match="positive finite"):
        load_audio(wav_path, max_duration_sec=0.0)


def test_load_audio_decodes_mp3_without_modifying_source(tmp_path: Path) -> None:
    wav_path = tmp_path / "stereo.wav"
    mp3_path = tmp_path / "stereo.mp3"
    _write_stereo_wav(wav_path, sr=44100, duration_s=2.0)
    ffmpeg_exe = configure_ffmpeg()
    subprocess.run(
        [
            str(ffmpeg_exe),
            "-y",
            "-v",
            "error",
            "-i",
            str(wav_path),
            "-codec:a",
            "libmp3lame",
            "-ar",
            "44100",
            "-ac",
            "2",
            str(mp3_path),
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )
    original_hash = hashlib.sha256(mp3_path.read_bytes()).hexdigest()

    loaded = load_audio(mp3_path, target_sr=22050, mono=True)

    assert loaded.sample_rate == 22050
    assert loaded.waveform.ndim == 1
    assert loaded.waveform.dtype == np.float32
    assert abs(loaded.duration_sec - 2.0) < 0.1
    assert hashlib.sha256(mp3_path.read_bytes()).hexdigest() == original_hash


def test_validate_waveform_rejects_nan_and_silence() -> None:
    with pytest.raises(ValueError):
        validate_waveform(np.array([0.0, np.nan, 0.1], dtype=np.float32), 22050, min_duration_sec=0.0)
    with pytest.raises(ValueError):
        validate_waveform(np.zeros(22050, dtype=np.float32), 22050, min_duration_sec=0.5)


def test_duration_policy_and_peak_normalization() -> None:
    sr = 22050
    wave_arr = np.ones(sr * 5, dtype=np.float32) * 0.25
    clipped = apply_duration_policy(wave_arr, sr, max_duration_sec=2.0, min_duration_sec=1.0)
    assert clipped.shape[0] == sr * 2

    normed = normalize_waveform(clipped, mode="peak")
    assert np.isclose(np.max(np.abs(normed)), 1.0)


def test_segmentation_modes() -> None:
    sr = 22050
    wave_arr = np.ones(sr * 25, dtype=np.float32)
    whole = segment_waveform(wave_arr, sr, mode="whole_track")
    assert len(whole) == 1

    segs = segment_waveform(wave_arr, sr, mode="fixed_segments", segment_duration_sec=10.0)
    assert len(segs) == 3
