# ArtistPulse v1 Model Readiness Audit

## Executive decision

**No new v1 training is authorized or recommended at this time.** Local files are technically sufficient to reproduce the historical eight-genre Week 3 benchmark, but their presence and the derived feature files do not authorize a new experiment. The latest rights assessments leave track-page evidence, rights-holder authority, and intended ML use unresolved; Stage 1.8 records zero tracks authorized for new training.

The configured ten-label target is not supported by the locally available FMA Small audio: the selected audio cohort has eight labels, with no Classical or Jazz tracks. The seven-genre metadata-screened candidate set is a possible future review scope, not a training-ready dataset.

## Scope and method

This was a local-evidence audit only. No training run, FMA/Jamendo audio decoding, new feature extraction, data download, package installation, or model changes were performed. The test suite uses generated synthetic fixtures; it did not process local dataset audio. Local audio availability and integrity counts below come from the existing files and manifests; they are not a new rights determination.

## Local resources and evidence

| Resource | Local availability and labels | Artists / integrity | Provenance and training status |
|---|---|---|---|
| FMA Small audio, `data/raw/fma_small/` | 3,000 MP3 files; 2,997 IDs match the selected manifest. The selected cohort has 2,997 tracks across eight genres: Electronic 374, Experimental 374, Folk 375, Hip-Hop 375, Instrumental 375, International 375, Pop 375, Rock 374. | 1,826 selected artists. `fma_audio_integrity.csv` records 2,997 valid/readable and 3 unreadable files; the three unreadable IDs are outside the selected cohort. All selected IDs have a local file. | Individual track licenses and intended ML use remain unresolved. No local evidence authorizes a new training run. |
| Existing FMA features, `data/processed/fma_features.csv` and split CSVs | 2,997 rows, 2,997 unique IDs, 75 numeric feature columns; 2,996 successful rows and one failed row. | Track 107535 failed because its decoded waveform was silent. The other 2,996 feature rows are reported complete and finite. | Derived-feature availability is not training permission. Stage 1.8 explicitly limits these features to historical use pending rights clarification. |
| FMA corrected license register | 2,997 unique selected track IDs. Corrected classifications: NC_RESTRICTED 1,462; ND_RESTRICTED 1,246; CC_BY 197; CC_BY_SA 75; OTHER_OR_CUSTOM 12; GENERIC_PUBLIC_DOMAIN_CLAIM 4; CC0 1. | Pool A contains 273 tracks / 172 artists. Excluding Pop yields the planned seven-genre set of 268 tracks / 169 artists. | All 2,997 have official-metadata declaration status, but all lack independently verified track-page evidence and have unconfirmed rights-holder authority. Pool A intended ML use is not confirmed; zero are documented as authorized. |
| MTG-Jamendo mood/theme metadata | `autotagging_moodtheme.tsv` is present; local EDA and Stage 1.7 records describe 18,486 tracks and mood/theme tags, not a single-label genre cohort. | No Jamendo audio files are present under `data/raw/mtg_jamendo/metadata` or its local tree. The Stage 1.7 report records 3,034 artists. | The local README states metadata is CC BY-NC-SA 4.0, audio has individual licenses, and the dataset is for non-commercial research/academic use. This is not a cleared ArtistPulse v1 genre-training source. |
| Existing Week 3 model | `models/genre_classifier.joblib` and its metadata exist. | Eight classes, 75 features, trained on 2,567 successful train+validation rows; the held-out test macro F1 recorded in the historical report is 0.4337. | Historical benchmark only. Do not copy, relabel, or load it as a new v1 model. The configured `models/v1/` artifact and metadata are absent. |

### Ten-label coverage

`configs/genres_v1.yaml` currently lists Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Pop, Rock, Classical, and Jazz. The local FMA Small selected audio and feature cohort contain only the first eight labels; Classical and Jazz have zero selected audio/features. Broader metadata labels do not establish locally available audio or usable training examples.

### Artist-disjoint feasibility

The existing full FMA manifests have 2,139 train, 429 validation, and 429 test records. Their recorded artist intersections are zero. The selected historical feature split has 2,138 successful training rows (one silent failure excluded), 429 validation rows, and 429 test rows.

The screened seven-class subset is much smaller: Electronic 53 tracks / 44 artists; Experimental 39 / 37; Folk 12 / 8; Hip-Hop 62 / 28; Instrumental 53 / 19; International 14 / 9; Rock 35 / 29. All 268 already have rows in the historical feature table, but that is not permission to reuse them. In the existing split, International has 13 train, 1 validation, and 0 test tracks. Thus the current split cannot produce an all-seven-class held-out test evaluation. A fresh artist-group split would be required after rights approval, and the 8-artist and 9-artist classes may still be too small for stable three-way evaluation.

## Existing implementation that can be reused

| Concern | Existing implementation | Readiness |
|---|---|---|
| Audio preprocessing | `src/artistpulse/preprocessing/audio_loader.py`, `audio_cleaner.py`, `segmentation.py`; configured at 22.05 kHz mono, peak-normalized, maximum 30 seconds. | Reusable only for an authorized cohort. |
| Feature extraction | `src/artistpulse/features/audio_features.py` and `feature_aggregation.py`; fixed handcrafted 75-feature schema, including MFCC, chroma, spectral, RMS, ZCR, and tempo summaries. | Reusable. Feature schema/config must be recorded with each experiment. |
| Artist-aware split generation | `scripts/split_dataset.py` uses `StratifiedGroupKFold` grouped by `artist_id`, checks pairwise artist overlap, and uses seed 42. Existing manifests have zero recorded artist overlap. | Useful prior art, but new additive manifests and class-coverage checks are needed. |
| Model factories | `src/artistpulse/modeling/pipelines.py` supports Dummy, Logistic Regression, Random Forest, Linear SVM, and RBF SVM. Linear models and SVMs use `StandardScaler` pipelines; the factories default to no class weighting. | Good comparison starting point; Week 3 settings/results do not determine the v1 winner. |
| Metrics | `src/artistpulse/modeling/evaluation.py` computes accuracy, macro precision/recall/F1, weighted F1, per-class metrics, and a confusion matrix for a supplied label list. | Reusable and class-list driven. |
| Inference/model metadata | `src/artistpulse/modeling/inference.py` validates recorded class names, ordered feature columns/count, estimator dimensions, and probability output. It suppresses unsupported probability claims. | Reusable for a new artifact with correct metadata. |
| API integration | `src/artistpulse/api/service.py` loads only the paths in `configs/genres_v1.yaml`; without a model it returns audio analysis and `prediction: null`. `src/artistpulse/api/app.py` exposes health, status, and analyze routes. `web/app.js` displays the model-unavailable state. | Already has an honest model-absent behavior. |

## Gaps and unresolved questions before training

1. **Rights and scope:** There is no documented per-track authority or written permission covering audio storage/processing, historical-feature reuse or new extraction, training/evaluation, model/derived-artifact distribution, attribution, ShareAlike, or commercial use. Creative Commons-style metadata declarations are not independent authority verification.
2. **Class support:** The local FMA Small audio cannot support ten classes. Even the screened seven-class subset has sparse artist counts and fails held-out International coverage in the existing split.
3. **Dataset loader rigidity:** `src/artistpulse/modeling/dataset.py` is Week 3-specific: it requires exactly 75 features and exactly eight expected classes. It checks train/validation track-ID overlap but does not check artist overlap itself. New training code must validate split manifests and artist IDs before loading features, accept the chosen recorded class set, and avoid changing historical Week 3 behavior.
4. **No v1 trainer/artifact:** Existing training scripts write Week 3 outputs and protect them from overwrite. No v1 training run, v1 model artifact, or v1 model metadata exists under `models/v1/`.
5. **Probability calibration:** The historical selected SVC does not provide probabilities. Any future confidence display must be based on actual model output and a documented calibration/validation procedure; otherwise return a class label without confidence.
6. **Candidate-plan discrepancy:** The corrected register yields 254 tracks / 161 artists for Pool A excluding Pop and International. `data/manifests/stage17_experiment_dataset_plan.csv` records 250 / 159 for its six-genre row. Reconcile this before using that alternative as an experiment manifest.

## Recommended scope

Keep the ten labels in configuration as a provisional future target. Do not claim a ten-class model is data-ready. Preserve the eight-class Week 3 model and evaluation strictly as historical evidence. If rights review succeeds, assess the existing seven-genre candidate set first, then create a fresh artist-disjoint split and enforce a pre-agreed per-class artist/support rule. If the seven-class split cannot support every class in train, validation, and test, obtain more authorized recordings or reduce the scope only through an explicit, documented decision. No class-count or accuracy claim should be inferred from metadata alone.

## Files and evidence inspected

- Configuration and application: `configs/genres_v1.yaml`, `configs/config.yaml`, `src/artistpulse/api/service.py`, `src/artistpulse/api/app.py`, `web/app.js`, `README.md`.
- Modeling and features: `src/artistpulse/modeling/dataset.py`, `pipelines.py`, `evaluation.py`, `inference.py`; `src/artistpulse/features/audio_features.py`, `feature_aggregation.py`; `src/artistpulse/preprocessing/audio_loader.py`, `audio_cleaner.py`, `segmentation.py`.
- Training/splitting: `scripts/split_dataset.py`, `run_genre_baselines.py`, `compare_genre_models.py`, `tune_genre_models.py`, `evaluate_final_genre_model.py`.
- Data and artifacts: `data/manifests/fma_selected_3000.csv`, `fma_audio_integrity.csv`, `fma_train.csv`, `fma_val.csv`, `fma_test.csv`, `fma_stage153_corrected_license_register.csv`, `stage17_experiment_dataset_plan.csv`, `data/processed/fma_features.csv`, the three split feature CSVs, `fma_feature_extraction_manifest.json`, `models/genre_classifier.joblib`, `models/genre_classifier_metadata.json`, `experiments/week3_final_model_selection.json`, `experiments/week3_final_evaluation.json`.
- Prior decisions: `reports/week3/final_model_report.md`, `reports/week4/stage153_rights_and_ml_use_assessment.md`, `stage153_final_readiness_decision.md`, `stage17_genre_selection.md`, `stage17_experiment_dataset_decision.md`, `stage17_final_readiness_decision.md`, `stage17_training_roadmap.md`, `stage18_feature_provenance_audit.md`, `stage18_seven_genre_feature_mapping.md`, and `stage18_final_training_authorization.md`.
- Test inventory: `tests/test_modeling_dataset.py`, `test_modeling_pipeline.py`, `test_modeling_evaluation.py`, `test_genre_inference.py`, audio/preprocessing/API tests, and the complete suite.

## Verification

- Existing test suite: **121 passed**, with 4 dependency deprecation warnings.
- No dataset-based training run was performed; tests may fit temporary synthetic models as test fixtures. No dataset/audio/weights were downloaded, and no dependencies were installed.
- Protected historical files under `data/processed/`, `data/manifests/`, `models/`, `experiments/`, `reports/week2/`, `reports/week3/`, and existing `reports/week4/` were hash-snapshotted before these reports. A post-write comparison is reported in the completion summary.
