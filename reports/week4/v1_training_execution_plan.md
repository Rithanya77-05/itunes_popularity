# ArtistPulse v1 Training Execution Plan

## Decision

**Do not train yet.** The current local audio and feature cohort is not documented as authorized for a new experiment. The application foundation is ready to consume a compatible v1 model, but there is no v1 artifact and no currently authorized dataset.

## Recommended model scope

Use a staged approach rather than forcing ten labels:

1. Preserve the existing eight-class Week 3 result as a separate historical benchmark. It is not a v1 model or a source of new training rows.
2. Keep the ten-label `configs/genres_v1.yaml` unchanged as a provisional target schema. The local FMA Small cohort has eight genres and zero selected Classical/Jazz tracks.
3. If, and only if, track-specific rights and intended-use clearance is documented, evaluate the seven-genre Pool A candidate as the first possible experiment: Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, and Rock. It contains 268 metadata-screened tracks from 169 artists, but zero are currently authorized. Its smallest classes have only 8 Folk artists and 9 International artists, and the existing candidate split has no International test examples.
4. Before fixing the first model’s class set, create a new artist-disjoint split and check class-by-split track and artist support against a pre-agreed minimum. If the set fails, obtain additional authorized recordings or request an explicit scope decision to drop the unsupported class. Do not quietly call a smaller set “ten-genre v1.”

The six-class alternative excluding Pop and International is 254 tracks / 161 artists when recalculated from the corrected register; the existing Stage 17 plan manifest says 250 / 159. Resolve this inconsistency before using that option. Neither candidate is presently cleared.

## Approval gates

Training may start only after all of these are satisfied:

1. **Rights evidence:** A human review documents the source, exact track IDs, license identity/version, rights-holder or track-page evidence, attribution, and permission or legal basis for audio storage, preprocessing, feature reuse/extraction, ML training/evaluation, and distribution of derived features and the trained model. Clarify commercial versus research-only use and any ShareAlike obligations. Metadata classification alone is not clearance.
2. **User approval:** The user explicitly approves the named dataset, exact class scope, experiment purpose, outputs/distribution, and the proposed training run after reviewing the rights outcome. This is separate from rights-holder permission.
3. **Data readiness:** The approved track list reconciles one-to-one with local audio/features and metadata; corrupt, missing, silent, duplicate, or ambiguously labeled records are handled explicitly. The class-support and artist-split checks pass.
4. **Implementation readiness:** Add a v1-specific, additive training path and generalize only the necessary data validation for the exact approved classes/features. Preserve all Week 3 data, model, reports, and scripts.

If FMA rights cannot be established, the practical route is to source or commission recordings whose documented terms expressly cover this intended ML use and model distribution, then create a new provenance manifest. Do not obtain new data until separately approved.

## Training and evaluation procedure after approval

### 1. Freeze the experiment specification

Record a unique experiment ID, dataset/manifest hashes, the exact approved track IDs, class names and order, feature schema, preprocessing settings, random seed (`42` unless a documented reason changes it), dependency/runtime versions, model candidates, tuning ranges, evaluation metrics, and licensing/attribution references. Store new outputs under v1-specific paths; never overwrite Week 3 artifacts.

The 75-feature path can be reused only if the approval explicitly covers those derived features. Otherwise, extract features from approved audio only after approval using the existing pipeline: 22.05 kHz mono, configured normalization and duration policy, fixed feature parameters, and finite-value validation.

### 2. Validate and split by artist

- Validate unique track IDs, non-empty class labels, complete ordered feature columns, numeric finite values, and declared source provenance.
- Keep duplicate recordings and same-artist/title variants in one group or exclude them using a documented rule. Do not split by track.
- Generate new train/validation/test manifests using an artist-grouped stratified method such as `StratifiedGroupKFold`; record the seed, split method, artist IDs, track counts, and per-class counts.
- Assert zero artist and track-ID overlap across all partitions. Check every selected class appears in each split before claiming all-class metrics.
- The current `dataset.py` assumes eight labels and 75 columns and only checks track-ID overlap for train/validation. New v1 validation must accept explicit approved classes/schema and verify artist leakage against manifests; do not weaken the historical Week 3 safeguards.
- If the available artists cannot support the pre-agreed class coverage, stop and request more authorized data or a documented class-scope change. Do not fall back silently to track-level random splitting.

### 3. Compare baselines

Start with a majority-class `DummyClassifier`, then compare:

- Logistic Regression with `StandardScaler`.
- Linear SVM with `StandardScaler`.
- RBF SVM with `StandardScaler`.
- Random Forest without feature scaling.

Fit scaling and any other data-dependent transforms using training data only. Compare unweighted and class-weighted variants only where class distribution justifies the comparison. Do not resample before the artist split. Use the same frozen partitions and seed for each model. Do not assume the Week 3 RBF SVM remains best.

### 4. Tune and select without test leakage

Use a small, predeclared hyperparameter search ranked primarily by validation macro F1. If there are enough independent artist groups, prefer group-aware folds within the training partition for tuning; otherwise keep tuning conservative and disclose the single validation split. Do not use the test set for feature selection, class weighting decisions, calibration, thresholds, or model selection.

After selection, refit on train plus validation, then evaluate the held-out artist-disjoint test partition exactly once. Preserve that test result as a v1 experiment record; any later model changes require a new experiment/test cohort.

### 5. Required evaluation

Report, for the exact recorded class list:

- Accuracy.
- Macro precision, macro recall, macro F1, and weighted F1.
- Per-class precision, recall, F1, support, and distinct-artist support.
- Confusion matrix with fixed class ordering.
- Split counts, artist counts, and uncertainty/limitations.

Do not report a metric for a class absent from the evaluated split as if it were measured. State explicitly if the support is too small for a credible class-level conclusion.

### 6. Probability and calibration policy

Only expose confidence/alternatives when the saved estimator actually emits valid probabilities and the probability estimates have been evaluated. If calibration is used, fit it using training data or artist-grouped validation folds, never the final test partition. Record the calibration method and report suitable probability metrics (for example log loss and Brier score) plus a calibration plot. Otherwise set probability support to false and return a predicted class without confidence. A raw SVC decision score must not be presented as a probability.

### 7. Save artifact and reproducibility metadata

Save only after approval and evaluation to:

- `models/v1/genre_classifier.joblib`
- `models/v1/genre_classifier_metadata.json`

Metadata must include exact `class_names` and their order; exact ordered `feature_columns` and count; estimator/pipeline and hyperparameters; preprocessing contract; seed; dataset and split-manifest hashes/references; row and artist counts; dependency/runtime versions; experiment ID and date; rights/attribution reference; probability/calibration status; and evaluation artifact paths. Validate the saved model against metadata by reloading it through `load_genre_model`.

New manifests, metrics, and plots should use v1-specific filenames under `data/manifests/`, `experiments/`, and `reports/week4/` (or a dedicated v1 experiment directory). Do not alter historical benchmark files or use historical performance as v1 performance.

## Application integration

1. Leave `configs/genres_v1.yaml` as the ten-label target configuration. The model metadata records the actual trained subset; do not claim untrained configured labels are supported.
2. Put the approved v1 model and metadata at the configured `models/v1/` paths. The current files do not exist; the old `models/genre_classifier.joblib` must not be copied or loaded as v1.
3. `src/artistpulse/modeling/inference.py` validates the artifact’s classes, exact ordered feature columns/count, and probability output. Ensure the trained feature columns are an ordered subset of current extractor outputs and match the metadata exactly.
4. `src/artistpulse/api/service.py` loads the configured v1 paths and uses current preprocessing/features. It rejects model classes outside the configured list and returns no prediction when the model is absent. Once installed, verify model class order, inference schema, real prediction values, unsupported probability behavior, and error handling.
5. `src/artistpulse/api/app.py` returns the service result through `/api/v1/analyze`; `web/app.js` renders the actual API prediction and already displays an honest unavailable state when `prediction` is null. Keep confidence and alternatives hidden unless the trained model supports validated probabilities.
6. Add focused tests for the approved v1 class subset, saved metadata/schema compatibility, artist overlap rejection, probabilities/calibration state, real inference output, model absence, and API response shape. Preserve the current tests and rerun the full suite.

## Current blockers and stop conditions

- Stage 1.8 authorizes zero candidate tracks for new training; Stage 1.5.3 still marks rights-holder authority unconfirmed and intended ML use unconfirmed.
- FMA Small has eight local genres, not ten. Classical and Jazz have no selected local audio/features.
- The proposed seven-class pool is metadata-screened only, with sparse artist support and an empty International test split in the existing partitions.
- Existing training scripts and the rigid dataset loader are Week 3-specific; the v1 model paths are empty.
- MTG-Jamendo is local metadata only, has mood/theme rather than the target labels, and is restricted/unresolved for this intended use.

Any one of these conditions is a stop; do not train, relabel the historical model, or report a v1 result until each relevant approval and readiness gate passes.

## Exact next action

Authorize a human rights review of the proposed 268-track, seven-genre FMA Pool A and obtain a written, track-specific outcome covering the intended ML and model-distribution uses. After that outcome is available, request a separate explicit approval for the exact training experiment. This audit does not itself grant rights or approval.
