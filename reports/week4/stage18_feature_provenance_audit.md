# ArtistPulse Stage 1.8 - Feature Provenance Audit

**Audit date:** 2026-12-03

## Feature file inventory

| File | Rows | Unique track IDs | Duplicate track IDs | Feature columns | Missing values | Infinite values |
|---|---|---|---|---|---|---|
| fma_features.csv | 2997 | 2997 | 0 | 75 | 75 | 0 |
| fma_train_features.csv | 2139 | 2139 | 0 | 75 | 75 | 0 |
| fma_val_features.csv | 429 | 429 | 0 | 75 | 0 | 0 |
| fma_test_features.csv | 429 | 429 | 0 | 75 | 0 | 0 |


All four files use the same 75 feature columns. The full file and train file contain one failed extraction row for track 107535; all 75 feature values are missing for that row. The validation and test files contain no missing or infinite feature values.

## Actual source cohort

- Selected manifest: 2,997 tracks.
- Extraction manifest attempted: 2,997 tracks.
- Successful: 2,996; failed: 1.
- Train: 2,139; validation: 429; test: 429.
- Failed track: 107535, silent waveform.
- Feature definitions: 13 MFCC means/stds, 12 chroma means/stds, spectral summary/contrast features, RMS, ZCR and tempo; 75 columns total.
- 22,050 Hz, mono, peak normalization, 30-second maximum, 2048 FFT, 512 hop.

The manifest establishes that local FMA audio was processed and that track IDs were mapped to feature rows. It does not establish rights to reuse or train on those derived features.

## Track-ID mapping

All 2,997 selected IDs are present in `fma_features.csv`; all 2,997 IDs map to source metadata and the corrected register. Candidate 107535 is not a Pool A candidate.
