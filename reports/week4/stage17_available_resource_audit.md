# ArtistPulse Stage 1.7 - Available Resource Audit

**Audit date:** 2026-12-03

## 1. Historical benchmark data and results

The existing Week 3 benchmark is an eight-class FMA experiment:

- 2,997 selected tracks in the manifest
- 2,996 successful extracted feature rows
- 75 handcrafted features
- 2,139 train metadata rows, 429 validation rows and 429 test rows
- One silent track, `107535`, is excluded
- Zero track overlap and zero artist overlap between official splits
- Final held-out test macro F1: 0.4337
- Selected model: RBF SVM

Protected historical artifacts include:

- `data/processed/fma_train_features.csv`
- `data/processed/fma_val_features.csv`
- `data/processed/fma_test_features.csv`
- `data/processed/fma_features.csv`
- `models/genre_classifier.joblib`
- `models/genre_classifier_metadata.json`
- `experiments/week3_final_evaluation.json`
- Week 3 reports and visualizations

These are historical evidence only. They must not be modified or overwritten.

## 2. Data usable for planning

The following are technically reusable for analysis and manifest design:

- `data/manifests/fma_selected_3000.csv`
- `data/manifests/fma_stage153_corrected_license_register.csv`
- `data/manifests/fma_train.csv`
- `data/manifests/fma_val.csv`
- `data/manifests/fma_test.csv`
- `data/manifests/fma_sgkf_folds.csv`
- Existing finite 75-dimensional feature CSVs
- The existing Week 3 model metadata and evaluation reports

Reuse of the feature matrices for a *new* training experiment is not currently rights-authorized.

## 3. Metadata-only resources

- FMA metadata archive CSV and Stage 1.5.3 corrected register
- Stage 1.6 five-candidate comparison
- MTG-Jamendo metadata TSVs and `track_license_review.csv`
- MTG-Jamendo 18,486-track mood/theme candidate metadata and 3,034 artists

MTG-Jamendo remains metadata-only; its track-level audio rights are unresolved and commercial use is restricted.

## 4. Candidate tracks awaiting rights clarification

Stage 1.5.3 identifies:

- Pool A: 273 tracks, 172 artists
- Pool B: 198 tracks, 119 artists
- 277 Stage 1.5 unverifiable rows reconciled as 197 CC BY, 75 CC BY-SA, 1 CC0 and 4 generic Public Domain claims

Every candidate remains subject to track-page evidence, rights-holder authority and written intended-ML-use confirmation.

## 5. Resources that must not be used for new audio processing

- FMA local MP3 files
- FMA selected historical audio-derived feature extraction
- MTG-Jamendo audio, because no audio was acquired
- Pretrained weights
- Any new audio download or extraction pipeline

The existence of 3,000 historical FMA MP3 files and 2,996 successful historical features does not authorize new processing or a new rights-sensitive experiment.

## Hardware and runtime

Available: 16 GB RAM, RTX 3050 Laptop GPU with 6 GB VRAM and 75-D feature data. The existing CPU-only 75-feature workflow is compatible and sufficiently practical. No package install or GPU test is performed in this stage.
