"""Unit tests for portable FFmpeg setup and MP3 decoding."""

from __future__ import annotations

import math
import os
import struct
import subprocess
import wave
from pathlib import Path

import audioread
import soundfile as sf

from artistpulse.utils.ffmpeg import configure_ffmpeg, get_ffmpeg_version


def _write_sine_wav(path: Path, freq_hz: float = 440.0, duration_s: float = 1.0, sr: int = 22050) -> None:
    """Create a clean 16-bit mono PCM WAV sine wave for audio pipeline tests."""
    num_samples = int(duration_s * sr)
    with wave.open(str(path), "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sr)
        frames = bytearray()
        for i in range(num_samples):
            sample = int(0.5 * 32767 * math.sin(2.0 * math.pi * freq_hz * i / sr))
            frames.extend(struct.pack("<h", sample))
        wav_file.writeframes(bytes(frames))


def test_portable_ffmpeg_version_and_path() -> None:
    ffmpeg_exe = configure_ffmpeg()
    assert ffmpeg_exe.is_file()
    assert str(ffmpeg_exe.parent) in os.environ.get("PATH", "").split(os.pathsep)

    version_line = get_ffmpeg_version(ffmpeg_exe)
    assert "ffmpeg version" in version_line.lower()


def test_mp3_encode_and_decode(tmp_path: Path) -> None:
    ffmpeg_exe = configure_ffmpeg()
    wav_in = tmp_path / "sine_440hz.wav"
    mp3_path = tmp_path / "sine_440hz.mp3"
    wav_out = tmp_path / "decoded.wav"

    _write_sine_wav(wav_in, freq_hz=440.0, duration_s=1.0, sr=22050)

    # Encode WAV -> MP3 using portable FFmpeg
    subprocess.run(
        [str(ffmpeg_exe), "-y", "-i", str(wav_in), "-b:a", "192k", str(mp3_path)],
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )
    assert mp3_path.is_file() and mp3_path.stat().st_size > 0

    # Decode MP3 -> WAV using portable FFmpeg
    subprocess.run(
        [str(ffmpeg_exe), "-y", "-i", str(mp3_path), str(wav_out)],
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )
    data, sr = sf.read(wav_out)
    assert sr == 22050
    assert len(data) > 20000

    # Also verify direct MP3 decoding via audioread (which uses FFmpeg on PATH)
    with audioread.audio_open(str(mp3_path)) as f:
        assert f.samplerate == 22050
        assert f.channels == 1
        assert f.duration >= 0.9
