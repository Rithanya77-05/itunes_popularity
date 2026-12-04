"""Project-local portable FFmpeg configuration and verification."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from artistpulse.utils.config import load_config, resolve_path


def configure_ffmpeg(ffmpeg_bin_dir: Path | str | None = None) -> Path:
    """Prepend the portable FFmpeg bin directory to process-local PATH."""
    if ffmpeg_bin_dir is None:
        config = load_config()
        bin_dir = resolve_path(config, "ffmpeg_bin_dir")
    else:
        bin_dir = Path(ffmpeg_bin_dir).resolve()

    ffmpeg_exe = bin_dir / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if not ffmpeg_exe.is_file():
        raise FileNotFoundError(
            f"Portable FFmpeg executable not found at: {ffmpeg_exe}. "
            "Ensure portable FFmpeg is extracted into D:\\music\\tools\\ffmpeg\\bin."
        )

    current_path = os.environ.get("PATH", "")
    path_parts = current_path.split(os.pathsep) if current_path else []
    bin_str = str(bin_dir)
    if bin_str not in path_parts:
        os.environ["PATH"] = f"{bin_str}{os.pathsep}{current_path}" if current_path else bin_str

    return ffmpeg_exe


def get_ffmpeg_version(ffmpeg_exe: Path | None = None) -> str:
    """Return the first line of `ffmpeg -version` output."""
    exe = str(ffmpeg_exe or configure_ffmpeg())
    result = subprocess.run(
        [exe, "-version"],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    first_line = result.stdout.splitlines()[0] if result.stdout else ""
    if not first_line:
        raise RuntimeError("FFmpeg returned empty version output.")
    return first_line
