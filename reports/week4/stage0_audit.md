# ArtistPulse Stage 0 — Repository and Benchmark Audit

**Audit date:** 2026-11-28  
**Scope:** Repository structure, existing artifacts, source and test review, dataset and split integrity, and reproducibility constraints. This audit created only the Stage 0 reports in `reports/week4/`. It did not modify, regenerate, delete, or retrain any Week 1–3 artifact.

## Executive findings

- The historical selected dataset contains **2,997 unique tracks**, after three known-invalid source tracks (`99134`, `108925`, `133297`) were excluded from the original 3,000-track selection.
- Feature extraction recorded **2,996 successes and one explicit failure** (`107535`, silent waveform). Successful rows have 75 finite numerical features.
- Metadata split sizes are **2,139 train / 429 validation / 429 historical test**. Successful feature rows are **2,138 / 429 / 429**, respectively.
- The fresh structural audit found **zero track overlap** and **zero artist overlap** across the original splits. In particular, combined original train + validation artists and historical test artists have **zero overlap**.
- The original trained pipeline and its metadata are present. The complete project test suite passes: **65 passed**, with three pre-existing audio-library deprecation warnings.
- The selected 3,000 local MP3 files are not the complete FMA Small audio archive. No valid audio for the proposed unseen-artist pool is locally available; no audio or model weights were downloaded during this audit.
- `D:\music` is not a Git repository, so the project currently has no commit identifier to anchor code provenance.

## Project structure inspected

| Area | Contents and role |
|---|---|
| `configs/` | Project paths, seed, audio preprocessing, feature parameters, selection settings |
| `data/raw/fma/` | FMA metadata archive and extracted metadata (`tracks.csv`, `genres.csv`, related files) |
| `data/raw/fma_small/` | 3,000 local MP3 files from the original selected experiment |
| `data/raw/mtg_jamendo/metadata/` | Jamendo mood/theme metadata and its license file; no relevance to the current genre benchmark |
| `data/manifests/` | Selected-track list, official project splits, extraction integrity, and EDA manifests |
| `data/processed/` | Pilot and complete 75-feature outputs, split CSVs, checkpoint/journal |
| `src/artistpulse/data/` | FMA/Jamendo parsing, audio verification, downloads, remote ZIP range extraction |
| `src/artistpulse/preprocessing/` | Audio loading, duration/silence validation, peak normalization, segmentation |
| `src/artistpulse/features/` | Librosa feature calculations and segment-to-track aggregation |
| `src/artistpulse/modeling/` | Validated split loader, sklearn model factories, evaluation, explainability, inference |
| `scripts/` | Metadata/EDA, selection, split, audio verification/extraction, Week 3 experiments and inference |
| `tests/` | Selection/split, audio, metadata, feature extraction, modeling, inference, and remote ZIP tests |
| `experiments/`, `models/`, `reports/week1–3/`, `logs/` | Historical experiment outputs, final classifier, reports/figures, and logs |
| `tools/ffmpeg/` | Local FFmpeg/FFprobe binaries and documentation |

No model-embedding extraction implementation or MERT/PyTorch dependencies are present. The current `.venv` has Python 3.12.10, NumPy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, and librosa 1.0.1; `torch`, `transformers`, `torchaudio`, and `nnAudio` are not installed.

## Dataset and split integrity

The original FMA Small selection has no duplicate track IDs, includes all eight top-level genres, and is nearly balanced. The selected manifest lists 1,826 distinct artists.

| Split | Metadata tracks | Successful feature rows | Distinct artists | Track genre counts (Electronic / Experimental / Folk / Hip-Hop / Instrumental / International / Pop / Rock) |
|---|---:|---:|---:|---|
| Train | 2,139 | 2,138 | 1,305 | 266 / 266 / 268 / 268 / 267 / 269 / 268 / 267 |
| Validation | 429 | 429 | 260 | 54 / 54 / 54 / 53 / 54 / 53 / 53 / 54 |
| Historical test | 429 | 429 | 261 | 54 / 54 / 53 / 54 / 54 / 53 / 54 / 53 |
| **Total** | **2,997** | **2,996** | **1,826** | **374 / 374 / 375 / 375 / 375 / 375 / 375 / 374** |

Verified:

- Track-ID overlap: train/validation **0**, train/test **0**, validation/test **0**.
- Artist overlap: train/validation **0**, train/test **0**, validation/test **0**.
- **Combined train + validation versus historical test artist overlap: 0.**
- All 2,997 selected IDs are unique; all have local audio paths. There are 3,000 MP3s on disk, corresponding to the original selection before removal of the three invalid tracks.
- Full feature table: 2,997 rows, 2,996 successes, 1 failure, 75 feature columns, no duplicate IDs.
- Successful feature rows contain **0 missing and 0 infinite feature values**. Track `107535` is explicitly marked failed; it remains in the training split CSV but is removed by the dataset loader's `extraction_status == "success"` filter.
- Model inputs exclude `track_id`, `genre_top`, `extraction_status`, and `error_message`. The loader requires exactly 75 numeric columns, identical and ordered across train/validation, all eight labels, and finite values.
- Existing feature CSVs preserve split membership: 2,139 train rows (2,138 successful), 429 validation rows, and 429 test rows.

The original test result has already been used and is now **historical only**: 44.29% accuracy and 0.4337 macro F1. The audit inspected test metadata and feature-table structure to verify counts and artist separation; it did not fit a model, compute new test metrics, or use those results for new model choices.

## Existing implementation and reusable components

- `src/artistpulse/data/fma_metadata.py` reads FMA metadata and supports artist-group split analysis.
- `src/artistpulse/preprocessing/audio_loader.py` loads mono audio and resamples to the configured rate; `audio_cleaner.py` validates duration/silence and peak-normalizes; `segmentation.py` supports fixed windows.
- `src/artistpulse/features/audio_features.py` computes MFCC, chroma, spectral, RMS, ZCR, and tempo features. `feature_aggregation.py` handles track records.
- `src/artistpulse/modeling/dataset.py` is a good starting point for strict metadata exclusion and train/validation loading. Its single-test loader must **not** be reused for new development with the historical test.
- `src/artistpulse/modeling/pipelines.py` already provides Logistic Regression, Linear SVM, RBF SVM, Random Forest, and DummyClassifier factories. SVM/Logistic Regression scaling is kept inside pipelines.
- `src/artistpulse/modeling/evaluation.py` provides stable metrics, class reports, and confusion matrices. `inference.py` checks feature schema and finite values.
- Week 3 model selection used validation macro F1 only; final model metadata records one test evaluation and no test-based selection.

## Technical weaknesses and safeguards for new work

1. The handcrafted representation is a 75-value global summary over short audio excerpts. It discards much temporal, arrangement, and longer-range musical context; tempo is a single global estimate.
2. The historical validation results were used for multiple model comparisons/tuning, and the historical test was evaluated once. Neither is an untouched evaluation set for future models.
3. FMA's genre labels are broad and can overlap perceptually. Class balance does not remove label ambiguity or artist-specific variation.
4. `scripts/split_dataset.py` catches a broad `Exception` and silently changes to a `GroupShuffleSplit` fallback; new split creation should log the exact method, assert artist disjointness, and fail loudly on unexpected errors.
5. In that script, `artist_aware_split` is annotated as returning three frames but returns three frames plus a method string. Runtime tests pass, but the annotation is inaccurate.
6. `extract_track_features` converts exceptions to explicit failed rows, which preserves failures, but its saved error text is truncated. Keep the existing status/error pattern and retain full diagnostic logs for new extraction.
7. Original selection/split scripts write canonical Week 2 paths directly. Do not rerun them in this workspace. The README's end-to-end Week 3 reproduction instructions assume a clean output tree; reproduce in a disposable copy/versioned output directory.
8. The local workspace has no Git history. Record source/model revisions and SHA-256 hashes for all new manifests and outputs before any future experiment.

## Verification and preservation

`D:\music\.venv\Scripts\python.exe -m pytest -q` completed with **65 passed, 3 warnings in 11.09 seconds**. The warnings are existing `aifc`, `audioop`, and `sunau` deprecations from `audioread`.

The saved Week 3 classifier, model metadata, feature CSVs, manifests, and reports were present during the audit. No Week 1–3 data, model, report, or experiment output was rewritten. New experiment artifacts should use versioned paths, for example `data/manifests/week4_v1/`, `data/processed/week4_v1/`, `experiments/week4_v1/`, `models/week4_v1/`, and `logs/week4_v1/`.

## Sources

- Local FMA source and metadata manifest: `data/manifests/metadata_download_manifest.json`.
- FMA project documentation: [mdeff/fma](https://github.com/mdeff/fma), [FMA paper](https://arxiv.org/abs/1612.01840).
- Existing records: `data/manifests/fma_selection_summary.json`, `data/manifests/fma_small_eda_summary.json`, `data/processed/fma_feature_extraction_manifest.json`, and `reports/week2/split_analysis.md`.
