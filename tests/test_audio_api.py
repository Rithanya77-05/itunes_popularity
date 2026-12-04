"""Integration tests for the upload API using synthetic audio only."""

from __future__ import annotations

import io
import json
import math
import struct
import subprocess
import wave
from pathlib import Path

from fastapi.testclient import TestClient
import numpy as np
import pandas as pd
from joblib import dump
from sklearn.dummy import DummyClassifier

from artistpulse.api.app import create_app
from artistpulse.api.service import AudioAnalysisService
from artistpulse.features.audio_features import extract_segment_features
from artistpulse.utils.config import load_genre_labels
from artistpulse.utils.ffmpeg import configure_ffmpeg


def _wav_bytes(duration_seconds: float = 2.0, sample_rate: int = 22050) -> bytes:
    buffer = io.BytesIO()
    sample_count = int(duration_seconds * sample_rate)
    with wave.open(buffer, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        frames = bytearray()
        for index in range(sample_count):
            sample = int(
                0.4
                * 32767
                * math.sin(2.0 * math.pi * 440.0 * index / sample_rate)
            )
            frames.extend(struct.pack("<h", sample))
        output.writeframes(frames)
    return buffer.getvalue()


def _client_without_model(tmp_path: Path) -> TestClient:
    service = AudioAnalysisService(
        model_artifact=tmp_path / "missing.joblib",
        model_metadata=tmp_path / "missing.json",
    )
    return TestClient(create_app(service=service))


def test_health_status_and_frontend_show_model_unavailable(tmp_path: Path) -> None:
    client = _client_without_model(tmp_path)

    health = client.get("/api/v1/health")
    status = client.get("/api/v1/status")
    page = client.get("/")

    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    assert status.status_code == 200
    assert status.json()["model_available"] is False
    assert status.json()["model_classes"] == []
    assert "not installed yet" in status.json()["reason"]
    assert page.status_code == 200
    assert "ArtistPulse" in page.text
    assert "v1.0" in page.text


def test_upload_runs_real_features_and_returns_no_fake_prediction(
    tmp_path: Path, monkeypatch,
) -> None:
    service = AudioAnalysisService(
        model_artifact=tmp_path / "missing.joblib",
        model_metadata=tmp_path / "missing.json",
    )
    client = TestClient(create_app(service=service))
    analyzed_paths: list[Path] = []
    analyze_file = service.analyze_file

    def track_temporary_path(path: Path, filename: str) -> dict:
        analyzed_paths.append(path)
        return analyze_file(path, filename)

    monkeypatch.setattr(service, "analyze_file", track_temporary_path)

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("sample.wav", _wav_bytes(), "audio/wav")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "sample.wav"
    assert payload["sample_rate_hz"] == 22050
    assert payload["model_status"]["model_available"] is False
    assert payload["prediction"] is None
    assert payload["explanation"] is None
    assert len(payload["features"]) == 75
    assert set(payload["characteristics"]) == {
        "tempo_bpm",
        "rms_mean",
        "spectral_centroid_mean",
        "spectral_bandwidth_mean",
        "zcr_mean",
    }
    assert len(analyzed_paths) == 1
    assert not analyzed_paths[0].exists()


def test_upload_accepts_generated_mp3(tmp_path: Path) -> None:
    source = tmp_path / "synthetic.wav"
    source.write_bytes(_wav_bytes())
    encoded = tmp_path / "synthetic.mp3"
    ffmpeg = configure_ffmpeg()
    subprocess.run(
        [
            str(ffmpeg),
            "-y",
            "-v",
            "error",
            "-i",
            str(source),
            "-codec:a",
            "libmp3lame",
            "-ar",
            "22050",
            "-ac",
            "1",
            str(encoded),
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    client = _client_without_model(tmp_path)

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("synthetic.mp3", encoded.read_bytes(), "audio/mpeg")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "synthetic.mp3"
    assert payload["prediction"] is None
    assert len(payload["features"]) == 75


def test_upload_caps_audio_longer_than_configured_analysis_window(
    tmp_path: Path,
) -> None:
    client = _client_without_model(tmp_path)

    response = client.post(
        "/api/v1/analyze",
        files={
            "file": (
                "long.wav",
                _wav_bytes(duration_seconds=31.0),
                "audio/wav",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["duration_seconds"] == 30.0
    assert len(response.json()["features"]) == 75


def test_upload_runs_loaded_model_and_returns_its_probability(tmp_path: Path) -> None:
    labels = load_genre_labels()
    time_axis = np.arange(22050, dtype=np.float32) / 22050
    feature_columns = list(
        extract_segment_features(
            0.4 * np.sin(2 * np.pi * 440 * time_axis).astype(np.float32)
        )
    )
    training = pd.DataFrame(
        np.zeros((len(labels), len(feature_columns))),
        columns=feature_columns,
    )
    model = DummyClassifier(strategy="prior").fit(training, list(labels))
    model_path = tmp_path / "model.joblib"
    metadata_path = tmp_path / "metadata.json"
    dump(model, model_path)
    metadata_path.write_text(
        json.dumps(
            {
                "feature_columns": feature_columns,
                "feature_count": len(feature_columns),
                "class_names": [str(label) for label in model.classes_],
                "probabilities_available": True,
            }
        ),
        encoding="utf-8",
    )
    service = AudioAnalysisService(
        model_artifact=model_path,
        model_metadata=metadata_path,
    )
    client = TestClient(create_app(service=service))

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("sample.wav", _wav_bytes(), "audio/wav")},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["model_status"]["model_available"] is True
    assert result["model_status"]["confidence_available"] is True
    assert result["prediction"]["genre"] in labels
    assert result["prediction"]["confidence"] == 0.1
    assert result["prediction"]["confidence_label"] == "model probability"
    assert len(result["prediction"]["alternatives"]) == 3


def test_upload_rejects_unsupported_and_malformed_files(tmp_path: Path) -> None:
    client = _client_without_model(tmp_path)

    unsupported = client.post(
        "/api/v1/analyze",
        files={"file": ("sample.txt", b"not audio", "text/plain")},
    )
    malformed = client.post(
        "/api/v1/analyze",
        files={"file": ("broken.wav", b"not a wav", "audio/wav")},
    )

    assert unsupported.status_code == 415
    assert malformed.status_code == 422


def test_upload_rejects_empty_and_oversized_files(tmp_path: Path) -> None:
    client = _client_without_model(tmp_path)
    client.app.state.upload_max_bytes = 8

    empty = client.post(
        "/api/v1/analyze",
        files={"file": ("empty.wav", b"", "audio/wav")},
    )
    oversized = client.post(
        "/api/v1/analyze",
        files={"file": ("large.wav", b"0123456789", "audio/wav")},
    )

    assert empty.status_code == 422
    assert oversized.status_code == 413
