# ArtistPulse Stage 0 — Fresh Evaluation Dataset Proposal

## Decision

A new artist-independent FMA Small evaluation set of approximately 400–800 tracks is feasible from local metadata. A reproducible prototype yields a **614-track final evaluation set**, a **616-track new validation set**, and **2,477 fresh training tracks** after limiting each unseen artist to at most 20 selected tracks. Combined with the existing successful original train + validation rows, the proposed training pool is **5,044 tracks**.

This is a metadata feasibility result, **not an approved or downloaded audio dataset**. Each track's individual audio license still requires review before any future download or use.

## Source data and exclusions

The local official `tracks.csv` contains 106,574 tracks; 8,000 are in FMA Small, with 1,000 tracks in each of the eight target top-level genres. The original selected experiment contains 2,997 valid track IDs and 1,826 artists. This proposal excludes every artist in the union of original train, validation, and historical test splits (the same 1,826 artists), as well as:

- Unknown/non-populated license metadata.
- Known invalid audio IDs `99134`, `108925`, and `133297`.
- Tracks outside FMA Small, missing a known one of the eight `genre_top` labels, or missing an artist ID.

No track ID is duplicated in the official FMA Small metadata. Candidate track counts below are based on metadata only.

## Unseen-artist availability by genre

“Unseen” means the artist does not occur in any original split. “License label present” means only that the metadata field is non-empty; it is **not** a legal clearance.

| Genre | Unseen tracks with known label, before license/audio screen | Unseen artists | Non-empty license label, after invalid-audio exclusion |
|---|---:|---:|---:|
| Electronic | 562 | 73 | 562 |
| Experimental | 511 | 102 | 510 |
| Folk | 540 | 52 | 535 |
| Hip-Hop | 571 | 33 | 571 |
| Instrumental | 499 | 14 | 499 |
| International | 566 | 51 | 566 |
| Pop | 548 | 56 | 548 |
| Rock | 548 | 110 | 547 |
| **Total** | **4,345** | **483 distinct artists across genres** | **4,338 tracks / 480 artists after all exclusions** |

Per-genre artist counts can sum to more than the distinct-artist total because some artists have tracks assigned to multiple top-level genres. Instrumental is the major group-size constraint: only 14 unseen artists contribute its candidate tracks. Several artists are prolific; the largest unseen artist contributes up to 208 tracks in one genre.

## Individual license limitations

FMA documentation states that each audio file is licensed by its artist; the metadata includes a per-track license label, not a blanket license for all audio. Among the 4,338 metadata candidates after excluding the known invalid audio:

- 3,384 labels contain a NonCommercial term.
- 1,338 contain a NoDerivatives term.
- 1,732 contain a ShareAlike term.
- 4,226 contain an Attribution term.
- 106 are marked Public Domain or CC0.

These categories overlap. Their presence does not establish that the specific planned use, model, or any redistribution is permitted. In particular, MERT's own CC BY-NC 4.0 model license does not override track-level terms; NonCommercial/NoDerivatives conditions need human review for the intended feature-extraction/training use. Before downloading any candidate, resolve its exact FMA track ID to the authoritative individual license and rights page, retain the evidence and license URL/version, and exclude unclear or incompatible records. This report is not legal advice.

Five unseen-artist tracks have no license label. Two of the three known-invalid IDs (`108925` and `133297`) fall in the otherwise unseen candidate pool and have local MP3 paths, but are already known corrupt and are excluded. There are **no usable unseen-candidate audio files locally available**. The current 3,000 local MP3s are the original selection; no new audio was downloaded.

## Deterministic split feasibility prototype

After filtering to 4,338 non-invalid tracks with non-empty license labels, cap the candidate pool at **20 tracks per artist**, sampling deterministically with NumPy seed 42 in sorted artist-ID order. This limits domination by one prolific artist and leaves 3,707 candidate tracks across 480 unseen artists. Then sort by track ID and apply `StratifiedGroupKFold(n_splits=6, shuffle=True, random_state=42)`. The simulation assigns fold 1 to final evaluation, fold 2 to validation, and folds 0, 3, 4, and 5 to fresh training.

| Role | Fresh tracks | Distinct artists | Electronic | Experimental | Folk | Hip-Hop | Instrumental | International | Pop | Rock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fresh training folds | 2,477 | 321 | 365 | 328 | 288 | 285 | 153 | 364 | 331 | 363 |
| New validation (fold 2) | 616 | 80 | 90 | 81 | 76 | 67 | 33 | 94 | 83 | 92 |
| Fresh final evaluation (fold 1) | **614** | **79** | **92** | **82** | **71** | **75** | **33** | **88** | **82** | **91** |
| **Capped candidate total** | **3,707** | **480** | **547** | **491** | **435** | **427** | **219** | **546** | **496** | **546** |

The 614-track evaluation meets the approximate 400–800 target and has all eight genres. It is not perfectly balanced: the available artist pool limits Instrumental support. A max-20-per-artist cap reduces but does not eliminate cluster dependence. Report track-level metrics and artist-clustered uncertainty; do not claim that 614 tracks are 614 independent artists.

Combine the 2,477 fresh training tracks with the existing **2,567 successful original train + validation tracks** (do not include any historical test data) for an estimated 5,044-row training pool. Proposed group counts are 1,886 training artists, 80 validation artists, and 79 evaluation artists. By construction, original train + validation artists do not occur in the fresh pool; the 6-fold artist-group split keeps the three new partitions disjoint. The historical test artists are absent from all three new partitions.

The original validation rows were already used in Week 3 model development; if reused as training, label them as development-history data, not a fresh validation estimate. All new model selection must use the new artist-disjoint validation fold. The historical test set is excluded entirely from new training, validation, feature selection, and scoring.

## Recommendation for selection and locking

1. Store a versioned candidate manifest with track ID, artist ID, genre, source license label/URL, audio path/checksum status, exclusion reason, and seed.
2. Re-run the deterministic cap and group split only after individual licensing and audio readability checks. Pin the Python/scikit-learn versions, sort order, seed, and fold assignment; save hashes.
3. Freeze and access-control the evaluation manifest. Develop and select models on the 5,044-row training pool and new validation fold only.
4. Extract final-evaluation embeddings/features only after model selection, then evaluate the selected pipeline once. Never use historical test results to rank new models.

## Sources

- [Official FMA repository and data description](https://github.com/mdeff/fma); [FMA paper](https://arxiv.org/abs/1612.01840).
- Local metadata: `data/raw/fma/fma_metadata/fma_metadata/tracks.csv`.
- Local selection and exclusions: `data/manifests/fma_selected_3000.csv`, `data/manifests/fma_selection_summary.json`, `data/manifests/fma_audio_integrity.csv`.
- FMA's metadata describes per-track licensing; the original audio files remain individually licensed by artists. The exact license for each proposed new track remains to be verified before use.
