"""Unit tests for audio integrity verification."""

from __future__ import annotations

import math
import struct
import subprocess
import wave
from pathlib import Path

from artistpulse.data.audio_verify import (
    get_fma_track_path,
    verify_fma_small_integrity,
    verify_single_audio_file,
)
from artistpulse.utils.ffmpeg import configure_ffmpeg


def _write_sine_wav(path: Path, duration_s: float = 1.5, sr: int = 22050) -> None:
    num_samples = int(duration_s * sr)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(num_samples):
            val = int(0.4 * 32767 * math.sin(2.0 * math.pi * 440.0 * i / sr))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


def test_get_fma_track_path() -> None:
    path = get_fma_track_path(Path("D:/music/data/raw/fma/fma_small"), 2)
    assert path.parts[-2:] == ("000", "000002.mp3")


def test_verify_single_and_batch_audio(tmp_path: Path) -> None:
    ffmpeg_exe = configure_ffmpeg()
    ffprobe_exe = ffmpeg_exe.parent / ("ffprobe.exe" if ffmpeg_exe.suffix == ".exe" else "ffprobe")

    audio_root = tmp_path / "fma_small"
    valid_mp3 = get_fma_track_path(audio_root, 1)
    valid_mp3.parent.mkdir(parents=True, exist_ok=True)

    wav_tmp = tmp_path / "tmp.wav"
    _write_sine_wav(wav_tmp, duration_s=1.5, sr=22050)
    subprocess.run(
        [str(ffmpeg_exe), "-y", "-i", str(wav_tmp), str(valid_mp3)],
        capture_output=True,
        check=True,
    )

    corrupt_mp3 = get_fma_track_path(audio_root, 2)
    corrupt_mp3.parent.mkdir(parents=True, exist_ok=True)
    corrupt_mp3.write_bytes(b"not_an_mp3_stream")

    res_valid = verify_single_audio_file(1, valid_mp3, str(ffmpeg_exe), str(ffprobe_exe), expected_duration_sec=1.5)
    assert res_valid["decode_success"] is True
    assert res_valid["sample_rate"] == 22050

    res_corrupt = verify_single_audio_file(2, corrupt_mp3, str(ffmpeg_exe), str(ffprobe_exe))
    assert res_corrupt["decode_success"] is False

    out_csv = tmp_path / "integrity.csv"
    df, summary = verify_fma_small_integrity(
        track_ids=[1, 2, 3],
        audio_root=audio_root,
        output_csv=out_csv,
        n_workers=1,
        expected_duration_sec=1.5,
    )
    assert out_csv.is_file()
    assert len(df) == 3
    assert summary["valid_tracks"] == 1
    assert summary["invalid_tracks"] == 2
    assert summary["missing_tracks"] == 1
    assert summary["unreadable_tracks"] == 1
