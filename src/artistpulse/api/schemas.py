"""Typed response schemas for the audio-analysis API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class InsightMeasurement(BaseModel):
    measurement_id: str
    label: str
    value: float = Field(allow_inf_nan=False)
    unit: str | None = None
    origin: Literal["extracted", "derived"]
    source_feature_keys: list[str] = Field(min_length=1)
    caveat: str | None = None


class RuleObservation(BaseModel):
    rule_id: str
    text: str
    origin: Literal["rule_based"]
    ruleset_version: str
    evidence_feature_keys: list[str] = Field(min_length=1)
    caveat: str


class InsightSection(BaseModel):
    category_id: str
    description: str
    measurements: list[InsightMeasurement] = Field(default_factory=list)
    observations: list[RuleObservation] = Field(default_factory=list)


class UnsupportedCapability(BaseModel):
    capability_id: str
    reason: str


class AudioInsights(BaseModel):
    schema_version: str
    ruleset_version: str
    sections: list[InsightSection]
    unsupported_capabilities: list[UnsupportedCapability]


class AlternativePrediction(BaseModel):
    genre: str
    probability: float


class GenrePrediction(BaseModel):
    genre: str
    confidence: float | None
    confidence_label: str | None
    alternatives: list[AlternativePrediction]


class ModelStatus(BaseModel):
    model_available: bool
    reason: str | None
    configured_genres: list[str]
    model_classes: list[str]
    confidence_available: bool
    max_upload_bytes: int
    supported_extensions: list[str]
    inactive_modules: list[str]


class AudioAnalysisResponse(BaseModel):
    filename: str
    duration_seconds: float
    sample_rate_hz: int
    features: dict[str, float]
    characteristics: dict[str, float]
    prediction: GenrePrediction | None
    model_status: ModelStatus
    explanation: None = None
