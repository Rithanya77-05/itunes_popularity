# ArtistPulse Stage 1.5.3 - Final Readiness Decision

**Decision date:** 2026-12-03

# READY FOR HUMAN RIGHTS REVIEW — CORRECTED REGISTER RECONCILED

## Reconciled result

- Pool A: 273 tracks, 172 artists.
- Pool B: 198 tracks, 119 artists.
- The Stage 1.5.2 classification counts are independently verified.
- 277 Stage 1.5 `UNVERIFIABLE` records are reconciled as 197 CC BY, 75 CC BY-SA, 1 CC0, and 4 generic Public Domain claims.

## Decision boundary

The register is ready for human rights review. It is not a rights-cleared register and grants no authorization for audio acquisition or experimentation.

## Integrity

All 2,997 IDs reconcile across the selected manifest, original metadata and historical registers. All artist, title, genre and raw license fields match.

No independent pre-Stage-1.5.3 cryptographic baseline is available; hashes below establish current state only.

## SHA-256 source hashes

| Source | SHA-256 |
| --- | --- |
| data/raw/fma/fma_metadata/fma_metadata/tracks.csv | f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b |
| data/manifests/fma_selected_3000.csv | af1e3bcbe641f25b0bca5df04869247686a8322b2c25532a72e3dd3c91e87bd4 |
| data/manifests/fma_track_license_recovery.csv | 16d6f7804f7d6cd38b76f3869268c6fb82c0ec5264576dabcb1b4a6a94321af2 |
| data/manifests/fma_stage151_license_evidence.csv | 6717cb6a4ca4196302bb94f32607f4e5552feb005edbb689b3555b5b846f7f16 |
| data/manifests/fma_stage152_candidate_validation.csv | f52b4fc2e02ea799463359c0bcf30f5dde3bae722fa6a3b0fd3ec56d9d3daa5a |


## SHA-256 new-output hashes

| New output | SHA-256 |
| --- | --- |
| data/manifests/fma_stage153_corrected_license_register.csv | 6d5fe74b5fecca69d5e63fb0a90e96137278d857e70b36227a006b6becba2c94 |
| scripts/build_fma_corrected_license_register.py | ce027eac395f6a67e33e05cf4940f67a2aba9f44d71bc8c720bc5b6a198e281d |
| src/artistpulse/data/fma_corrected_license_register.py | 52aab2b49aad810c1fbe6ed5c3de5139d3344c5d45b6b766937beaf89f724ac5 |
| tests/test_fma_corrected_license_register.py | 823c66cf3ea1818f648c9423feaaa35efccde17d3cf8cc746d7c15802bc440f6 |


## Testing

Run:

```text
.\.venv\Scripts\python.exe -m pytest tests/test_fma_corrected_license_register.py tests/test_fma_candidate_validation.py tests/test_fma_license_provenance.py tests/test_fma_license_recovery.py tests/test_metadata_parsers.py tests/test_selection_and_split.py -q
```

## Final decision

**READY FOR HUMAN RIGHTS REVIEW — CORRECTED REGISTER RECONCILED**
