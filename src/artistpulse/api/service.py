"""Audio preprocessing, feature extraction, and optional model inference."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

import audioread
import pandas as pd

from artistpulse.features.audio_features import extract_segment_features
from artistpulse.features.feature_aggregation import aggregate_segment_features
from artistpulse.modeling.inference import (
    load_genre_model,
    predict_genres,
    supports_probabilities,
)
from artistpulse.preprocessing.audio_cleaner import (
    apply_duration_policy,
    normalize_waveform,
)
from artistpulse.preprocessing.audio_loader import load_audio
from artistpulse.preprocessing.segmentation import segment_waveform
from artistpulse.utils.config import find_project_root, load_config, load_genre_labels


class InvalidAudioError(ValueError):
    """Raised when an uploaded file cannot be decoded or analyzed as audio."""


class AnalysisServiceProtocol(Protocol):
    """Interface used by the API to keep routing separate from analysis."""

    upload_policy: dict[str, Any]

    def status(self) -> dict[str, Any]: ...

    def analyze_file(self, file_path: Path, filename: str) -> dict[str, Any]: ...


class AudioAnalysisService:
    """Run the configured audio pipeline and use a v1 model only when present."""

    _AUDIO_ERRORS = (
        audioread.NoBackendError,
        EOFError,
        OSError,
        RuntimeError,
        ValueError,
    )

    def __init__(
        self,
        project_root: Path | None = None,
        model_artifact: Path | None = None,
        model_metadata: Path | None = None,
    ) -> None:
        self._root = project_root or find_project_root()
        self._project_config = load_config(self._root / "configs" / "config.yaml")
        self._v1_config = load_config(self._root / "configs" / "genres_v1.yaml")
        self._genres = load_genre_labels(self._root / "configs" / "genres_v1.yaml")
        self._upload_config = self._v1_config.get("upload", {})
        extensions = self._upload_config.get("supported_extensions")
        max_bytes = self._upload_config.get("max_bytes")
        if (
            not isinstance(extensions, list)
            or not extensions
            or any(
                not isinstance(extension, str)
                or not extension.startswith(".")
                for extension in extensions
            )
        ):
            raise ValueError("Upload configuration must define supported extensions.")
        if not isinstance(max_bytes, int) or max_bytes <= 0:
            raise ValueError("Upload configuration must define a positive max_bytes.")
        self.upload_policy = {
            "max_bytes": max_bytes,
            "supported_extensions": tuple(
                extension.lower() for extension in extensions
            ),
        }

        model_config = self._v1_config.get("model", {})
        configured_artifact = Path(
            model_config.get("artifact", "models/v1/genre_classifier.joblib")
        )
        configured_metadata = Path(
            model_config.get("metadata", "models/v1/genre_classifier_metadata.json")
        )
        self._model_path = (
            model_artifact
            if model_artifact is not None
            else self._resolve_project_path(configured_artifact)
        )
        self._metadata_path = (
            model_metadata
            if model_metadata is not None
            else self._resolve_project_path(configured_metadata)
        )
        self._model: Any | None = None
        self._metadata: dict[str, Any] | None = None
        self._model_reason: str | None = None

        artifact_exists = self._model_path.is_file()
        metadata_exists = self._metadata_path.is_file()
        if not artifact_exists and not metadata_exists:
            self._model_reason = (
                "The v1 model is not installed yet. Audio analysis remains available."
            )
        elif not artifact_exists or not metadata_exists:
            self._model_reason = (
                "The v1 model and its metadata must both be present before inference."
            )
        else:
            self._model, self._metadata = load_genre_model(
                self._model_path, self._metadata_path
            )
            unknown_classes = set(self._metadata["class_names"]) - set(self._genres)
            if unknown_classes:
                raise ValueError(
                    "Model metadata contains genres absent from the v1 configuration: "
                    f"{sorted(unknown_classes)}"
                )

    def _resolve_project_path(self, path: Path) -> Path:
        return path if path.is_absolute() else self._root / path

    def status(self) -> dict[str, Any]:
        """Return honest model readiness and supported upload capabilities."""
        probabilities_available = self._model is not None and self._metadata is not None and supports_probabilities(
            self._model, self._metadata
        )
        return {
            "model_available": self._model is not None,
            "reason": self._model_reason,
            "configured_genres": list(self._genres),
            "model_classes": (
                list(self._metadata["class_names"]) if self._metadata else []
            ),
            "confidence_available": probabilities_available,
            "max_upload_bytes": self.upload_policy["max_bytes"],
            "supported_extensions": list(
                self.upload_policy["supported_extensions"]
            ),
            "inactive_modules": [
                "mood analysis",
                "similar-track discovery",
                "artist discovery",
            ],
        }

    def analyze_file(self, file_path: Path, filename: str) -> dict[str, Any]:
        """Analyze a temporary upload without retaining it or inventing a prediction."""
        audio_config = self._project_config["audio"]
        feature_config = self._project_config["features"]
        max_duration = float(audio_config["clip_duration_sec"])
        min_duration = float(audio_config.get("min_valid_duration_sec", 1.0))

        try:
            loaded = load_audio(
                file_path,
                target_sr=int(audio_config["sample_rate"]),
                mono=bool(audio_config["mono"]),
                max_duration_sec=max_duration,
            )
            waveform = apply_duration_policy(
                waveform=loaded.waveform,
                sample_rate=loaded.sample_rate,
                max_duration_sec=max_duration,
                min_duration_sec=min_duration,
            )
            waveform = normalize_waveform(
                waveform,
                mode=str(audio_config.get("normalization", "peak")),
            )
            segments = segment_waveform(
                waveform,
                sample_rate=loaded.sample_rate,
                mode=str(audio_config.get("segmentation_mode", "whole_track")),
                segment_duration_sec=float(
                    audio_config.get("segment_duration_sec", 10.0)
                ),
            )
            segment_features = [
                extract_segment_features(
                    segment,
                    sample_rate=loaded.sample_rate,
                    n_mfcc=int(feature_config["n_mfcc"]),
                    n_chroma=int(feature_config["n_chroma"]),
                    n_fft=int(feature_config["n_fft"]),
                    hop_length=int(feature_config["hop_length"]),
                )
                for segment in segments
            ]
            features = aggregate_segment_features(segment_features)
        except self._AUDIO_ERRORS as exc:
            raise InvalidAudioError(
                "The upload could not be decoded or analyzed. Check that it is a "
                "supported, non-silent audio file with at least one second of audio."
            ) from exc

        characteristics = {
            name: features[name]
            for name in (
                "tempo_bpm",
                "rms_mean",
                "spectral_centroid_mean",
                "spectral_bandwidth_mean",
                "zcr_mean",
            )
        }
        return {
            "filename": filename,
            "duration_seconds": loaded.duration_sec,
            "sample_rate_hz": loaded.sample_rate,
            "features": features,
            "characteristics": characteristics,
            "prediction": self._predict(features),
            "model_status": self.status(),
            "explanation": None,
        }

    def _predict(self, features: dict[str, float]) -> dict[str, Any] | None:
        if self._model is None or self._metadata is None:
            return None

        columns = self._metadata["feature_columns"]
        missing = [column for column in columns if column not in features]
        if missing:
            raise RuntimeError(
                f"Feature extractor output is missing model columns: {missing}"
            )
        frame = pd.DataFrame(
            [[features[column] for column in columns]],
            columns=columns,
        )
        result = predict_genres(self._model, self._metadata, frame).iloc[0]
        probability_columns = [
            column
            for column in result.index
            if column.startswith("probability_")
        ]
        if not probability_columns:
            return {
                "genre": str(result["predicted_genre"]),
                "confidence": None,
                "confidence_label": None,
                "alternatives": [],
            }

        probabilities = sorted(
            (
                (column.removeprefix("probability_"), float(result[column]))
                for column in probability_columns
            ),
            key=lambda item: item[1],
            reverse=True,
        )
        predicted_genre = str(result["predicted_genre"])
        confidence = next(
            probability
            for genre, probability in probabilities
            if genre == predicted_genre
        )
        alternatives = [
            {"genre": genre, "probability": probability}
            for genre, probability in probabilities
            if genre != predicted_genre
        ][:3]
        return {
            "genre": predicted_genre,
            "confidence": confidence,
            "confidence_label": "model probability",
            "alternatives": alternatives,
        }
