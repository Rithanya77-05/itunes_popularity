# ArtistPulse Phase 2: Real Audio Intelligence Plan

## Scope and guardrails

This is an inspection and implementation plan only. No source, test, configuration, model, dataset, or historical artifact was changed. No audio, dataset, model weight, or dependency was downloaded or installed.

The existing API extracts 75 finite numeric features from the uploaded audio. Phase 2 should reuse that one extraction pass and add a deterministic interpretation layer. It must not imply that signal measurements are genre, instrument, key, artist, loudness, or mood predictions.

## 1. Existing capabilities

### Inspected files

- `configs/config.yaml`
- `src/artistpulse/features/audio_features.py`
- `src/artistpulse/features/feature_aggregation.py`
- `src/artistpulse/preprocessing/audio_loader.py`
- `src/artistpulse/preprocessing/audio_cleaner.py`
- `src/artistpulse/preprocessing/segmentation.py`
- `src/artistpulse/api/schemas.py`
- `src/artistpulse/api/service.py`
- `src/artistpulse/api/app.py`
- `src/artistpulse/modeling/inference.py`
- `src/artistpulse/modeling/explainability.py`
- `src/artistpulse/modeling/pipelines.py`
- `web/app.js`
- `web/index.html`
- `web/styles.css`
- `tests/test_audio_features.py`
- `tests/test_full_feature_extraction.py`
- `tests/test_audio_api.py`
- `tests/test_audio_preprocessing.py`
- `tests/test_audio_verification.py`
- `tests/test_modeling_explainability.py`
- `reports/week4/v1_functionality_audit.md`

### Current processing and API

- The configured path decodes audio to mono at 22,050 Hz, rejects clips shorter than one second, caps analysis at 30 seconds, and peak-normalizes before extraction.
- The current API uses `whole_track` segmentation. `extract_segment_features` checks shape, finiteness, and finite outputs. `aggregate_segment_features` returns one segment unchanged or takes an unweighted arithmetic mean of already-aggregated values across segments.
- `POST /api/v1/analyze` returns the filename, analyzed duration, sample rate, the 75-value `features` mapping, a five-value `characteristics` mapping, model prediction/status, and `explanation: null`. The existing upload route and response fields can remain intact.
- Existing `characteristics` reuses `tempo_bpm`, `rms_mean`, `spectral_centroid_mean`, `spectral_bandwidth_mean`, and `zcr_mean`.
- The frontend currently shows those five characteristics and a small feature snapshot. It already keeps genre prediction visibly unavailable when no compatible v1 model is loaded.
- Model explainability helpers compute model/validation-level importances and coefficients. They do not produce per-track attribution. The API does not currently return a per-track explanation.

## 2. Available feature inventory

The feature keys below were confirmed from the extractor at runtime; a generated one-second synthetic signal produced 75 finite values.

| Family | Feature keys | Count | What the current value supports |
|---|---|---:|---|
| MFCC | `mfcc_{1..13}_{mean,std}` | 26 | Compact spectral-envelope descriptors. Coefficients are not user-facing instrument or genre labels. |
| Chroma | `chroma_{1..12}_{mean,std}` | 24 | Twelve pitch-class energy summaries. They are not a detected key, chord sequence, or note transcription. |
| Spectral centroid | `spectral_centroid_{mean,std}` | 2 | Center-of-spectrum measurement and its frame variation; often described as a brightness proxy, not a perceptual guarantee. |
| Spectral bandwidth | `spectral_bandwidth_{mean,std}` | 2 | Spectral spread around the centroid and its frame variation. |
| Spectral rolloff | `spectral_rolloff_{mean,std}` | 2 | Frequency below the configured energy fraction and its frame variation. |
| Spectral contrast | `spectral_contrast_{1..7}_{mean,std}` | 14 | Contrast summaries across seven frequency bands; not source separation or instrument recognition. |
| RMS | `rms_mean`, `rms_std` | 2 | Mean and standard deviation of frame-level RMS from the STFT magnitude. Because the waveform is peak-normalized, these are relative signal measures, not source loudness. |
| Zero-crossing rate | `zcr_mean`, `zcr_std` | 2 | Frame-level sign-change rate and its variation; not a beat or rhythm detector. |
| Tempo | `tempo_bpm` | 1 | One global Librosa tempo estimate, without a beat grid or confidence value. |
| **Total** |  | **75** |  |

`duration_seconds` and `sample_rate_hz` are response metadata, not members of the 75-feature mapping. The API clips analysis to 30 seconds; longer uploads therefore do not describe the complete recording.

## 3. Proposed analysis architecture

### Data flow

1. Keep the existing loader, validation, duration policy, normalization, segmentation, and single feature extraction pass.
2. Pass the resulting feature mapping to a pure, deterministic insight builder. It must not load audio or call Librosa.
3. Validate required source keys and finite values before deriving an insight. Missing or non-finite required inputs must produce an explicit analysis error, not a success-shaped partial result.
4. Return raw features unchanged and attach versioned, typed insights with the exact source feature keys for provenance.
5. Keep learned predictions separate in the existing `prediction` field. Do not mix rule output with ML output or present a rule as a confidence score.

Proposed new module: `src/artistpulse/analysis/insights.py` (plus `src/artistpulse/analysis/__init__.py`). It would contain pure feature-to-insight functions and a ruleset/schema version. This separates derived interpretation from feature extraction and classifiers.

### Insight groups and permitted claims

| Group | Reuse from existing features | Safe initial output | Not supported by current extraction |
|---|---|---|---|
| Rhythm and tempo | `tempo_bpm`; optionally show its measured value | “Estimated global tempo” with BPM and a note that no beat grid or tempo confidence is available. | Beat positions, meter, groove, syncopation, or verified tempo accuracy. |
| Energy and intensity | `rms_mean`, `rms_std` | Relative RMS level and frame-level RMS variation, with an explicit peak-normalization caveat. | Absolute playback loudness or source recording gain. |
| Spectral and timbral | Centroid, bandwidth, rolloff, contrast, MFCCs | Display named measurements and carefully qualified spectral-envelope descriptors. | Instrument/source identification, genre, or a guaranteed perceptual adjective. |
| Dynamics and loudness | `rms_std` only | If useful, label it precisely as frame-level RMS variability. | LUFS/integrated loudness, loudness range, true peak, crest factor, or standards-based dynamic range. |
| Musical identity description | Chroma means and existing spectral/MFCC summaries | A “signal signature” describing measured spectral and pitch-class distribution. A derived normalized chroma entropy/concentration is possible if its zero-sum case is handled explicitly. | Artist identity, genre, key, chord progression, instrumentation, or cultural/style identity. |
| Experimental mood cues | Candidate inputs could include tempo and RMS/spectral variation | A separately versioned, opt-in rule output with evidence keys and an explicit experimental disclaimer; no probability or confidence. | A validated emotion or mood prediction. No current annotations or validated thresholds establish mood accuracy. |

For mood, do not emit a mood label in the first implementation until rule definitions and thresholds are explicitly reviewed. An initial response can identify the capability as unavailable with a reason; it must not populate a placeholder label. If later enabled, call outputs “experimental cues,” include the rule ID/version and contributing features, and never describe them as an ML prediction.

### Evidence classes

- **Extracted measurement:** copied from one of the existing 75 keys; include its unit and source key.
- **Derived measurement:** deterministic arithmetic over existing keys (for example a normalized chroma-distribution summary); include the formula version and all input keys.
- **Rule interpretation:** stable rule ID, version, evidence keys, and caveat; no confidence score.
- **ML prediction:** remains exclusively in `prediction`; currently unavailable when no model is installed.
- **Unsupported capability:** state what is missing and why; do not render a numeric value or fabricated chart.

## 4. Backend/API design

Keep `/api/v1/analyze`, upload validation, inference, and current response fields. Add an additive `insights` field to `AudioAnalysisResponse`, typed and defaulting to `None` for compatibility with older response payloads. New service responses would populate it; existing `features`, `characteristics`, `prediction`, `model_status`, and `explanation` semantics would not change.

Proposed types in `src/artistpulse/api/schemas.py`:

- `InsightMeasurement`: stable ID, label, finite numeric value, optional unit, origin (`extracted` or `derived`), and source feature keys.
- `RuleObservation`: stable rule ID, text, origin (`rule_based`), ruleset version, evidence feature keys, and caveat.
- `InsightSection`: category ID and ordered measurements/observations.
- `UnsupportedCapability`: capability ID and reason, with no fake measurement.
- `AudioInsights`: schema version, ordered sections, and unsupported capabilities.

`AudioAnalysisService.analyze_file` should call the pure builder with its existing `features` mapping. It should not rerun preprocessing or feature extraction. Schema validation should reject non-finite values and invalid provenance. Keep bad audio errors as the existing 422 path; treat an internal feature-schema mismatch as an explicit server-side analysis failure rather than attributing it to the uploaded audio.

## 5. Frontend integration plan

- Add an insights region inside the existing `#analysis-results`; preserve the current prediction, characteristics, feature snapshot, and explanation cards.
- Render sections and measurements only from `payload.insights`; use `textContent` and source-derived labels/units.
- Visually distinguish `Measured`, `Derived`, and `Experimental rule` outputs. Keep evidence/caveats adjacent to the text they qualify.
- Show an experimental mood cue only when the API actually returns an enabled rule observation. Keep unavailable mood/loudness/identity capabilities as concise text, not empty charts or placeholder predictions.
- Leave model prediction and confidence in their existing model-specific card. Do not infer confidence from deterministic rules.
- If an older API payload has no `insights`, retain the current results view without error.
- Avoid new buttons, filters, or charts unless a real interaction is needed; all displayed analysis remains driven by the current response.

Likely frontend files after approval: `web/index.html`, `web/app.js`, and `web/styles.css`.

## 6. Test strategy

### Unit tests

Add `tests/test_audio_insights.py` for:

- Mapping each supported output to the exact source feature keys, origin, and units.
- Derived chroma summaries, including all-zero input, one dominant bin, evenly distributed bins, and deterministic repeat calls.
- Rule boundaries once thresholds are approved: values below, at, and above each boundary; stable rule IDs/version; no probabilities.
- Missing required keys, NaN/Inf, invalid negative-domain inputs, and unknown schema versions. Verify explicit failure or explicit unsupported capability, never silent defaults.

Keep the existing extractor tests as regression checks: 75 keys, finite output, reproducibility, and aggregation behavior.

### API and frontend tests

- Extend `tests/test_audio_api.py` with synthetic WAV/MP3 requests and assert the additive response schema, unchanged existing keys, finite values, provenance, and null prediction when no model is installed.
- Test that malformed audio retains its current 422 response and that a feature-schema failure is distinguishable from invalid audio.
- Browser-test the insights section with actual API results: correct values/evidence, separate origin labels, no rendering for unsupported metrics, and no fabricated mood/model output.
- Re-run existing upload, player, reset, and report-download scenarios to detect UI regressions. Use the existing browser automation capability; do not add a project dependency unless repeatable CI browser tests are separately approved.

## 7. Limitations and risks

- Peak normalization removes original gain information; RMS cannot be presented as LUFS or absolute perceived loudness.
- Whole-track summaries hide local changes and musical sections. The current 30-second cap further limits what the analysis describes.
- A global tempo estimate has no confidence/beat grid and may be ambiguous; do not present it as verified ground truth.
- MFCC and spectral values are signal descriptors, not human-readable instrument, style, or genre classifications.
- Mean chroma is not key detection. Derived concentration/entropy must be labeled as a distribution summary, not “key certainty.”
- If segmentation changes from `whole_track`, current feature aggregation averages segment-level means/stds without duration weighting; interpretation must be revalidated before changing that configuration.
- Mood-rule thresholds have no validated annotations here. Enabling them without review would overstate what the features support.
- No compatible v1 model is currently available. Model confidence and per-track ML explanation remain unavailable; validation-level model importances are not per-track explanations.
- Adding schema fields is an additive API change, but consumers that reject unknown JSON fields should be checked. Keep the new field optional and preserve all current fields.

## 8. Exact implementation sequence after approval

1. **Define the insight contract:** add `src/artistpulse/analysis/__init__.py`, `src/artistpulse/analysis/insights.py`, and typed insight models in `src/artistpulse/api/schemas.py`. Freeze origin names, provenance keys, schema/ruleset version, and unsupported-capability wording.
2. **Implement and unit-test deterministic mapping:** add `tests/test_audio_insights.py`. Include no mood labels until thresholds are reviewed; test boundary and invalid-input behavior.
3. **Integrate once in the service:** update `src/artistpulse/api/service.py` to build insights from the already-extracted 75-feature mapping; preserve upload flow and existing fields. Extend `tests/test_audio_api.py` for WAV/MP3, schema compatibility, errors, and missing-model behavior.
4. **Render real response data:** update `web/index.html`, `web/app.js`, and `web/styles.css` for the insights region and provenance/caveat labels. Preserve current prediction-unavailable handling and existing controls.
5. **Verify end to end:** run focused feature/API tests, the complete `pytest -q` suite, `node --check web/app.js`, and browser checks for rendered measurements plus upload/playback/reset/download regressions.
6. **Review and document:** inspect the final response for unsupported claims, confirm no historical Week 3 files changed, then update implementation documentation only after results are verified.

## Existing test-suite result

Ran `pytest -q`: **121 passed, 4 dependency deprecation warnings**. No source or historical artifact was modified during this audit.
