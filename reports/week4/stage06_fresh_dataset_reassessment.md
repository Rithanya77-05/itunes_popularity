# ArtistPulse Stage 0.6 — Fresh Dataset Reassessment

**Status:** Metadata-only feasibility simulation; no benchmark manifest was created or frozen. License and audio clearance are still required.

## Corrected artist exclusion

The full initial selection contains 3,000 tracks and 1,828 distinct artists. The surviving official split manifests contain 1,826 artists; adding artists of the three excluded IDs yields 1,828. The three IDs map to artists `18011`, `18943`, and `21774`; the latter two were outside the surviving split artist set. Therefore, a correct fresh pool must exclude every artist in the *initial 3,000*, not merely the 2,997 surviving rows. Re-running that rule excludes the two invalid candidate tracks and produces 4,343 candidate rows from 481 distinct artists. The inventory of all 3,000 original and 4,345 Stage 0 preliminary candidate rows is in [stage06_fma_license_review_proposal.csv](./stage06_fma_license_review_proposal.csv).

## Explicit provisional eligibility screen

For feasibility planning only, apply these conservative metadata rules:

1. FMA Small, one of the eight known `genre_top` values, nonmissing artist ID, and artist absent from the complete initial 3,000-track selection.
2. Exclude known invalid source tracks and track IDs already in the initial selection.
3. Require a non-empty, recognizable Attribution/Creative Commons, CC0, or Public Domain *label*. Exclude missing labels, Art Libre pending exact license identification, and Public Domain Mark pending verification.
4. Exclude labels containing NoDerivatives pending human review of whether the planned feature/embedding use and any distribution is compatible. This is a conservative planning filter, **not** a legal determination that feature extraction is prohibited.
5. Retain NonCommercial labels only under the provisional assumption that the project is strictly non-commercial and does not redistribute source audio. Preserve Attribution obligations and ShareAlike flags for human review.

No track passes a human/legal clearance step today. Thus the number of **confirmed usable** tracks is zero. Applying the metadata-only screen above yields a *review queue*, not cleared data:

| Genre | Corrected metadata candidates | Artists before license screen | Review-queue tracks after rules | Artists after rules | After 20-per-artist cap |
|---|---:|---:|---:|---:|---:|
| Electronic | 562 | 73 | 463 | 63 | 457 |
| Experimental | 510 | 101 | 392 | 78 | 374 |
| Folk | 540 | 52 | 343 | 32 | 276 |
| Hip-Hop | 571 | 33 | 411 | 28 | 328 |
| Instrumental | 499 | 14 | 442 | 11 | 179 |
| International | 566 | 51 | 197 | 18 | 180 |
| Pop | 548 | 56 | 362 | 35 | 319 |
| Rock | 547 | 109 | 367 | 70 | 367 |
| **Total** | **4,343** | **481 distinct artists** | **2,977** | **327 distinct artists** | **2,480** |

Artist counts by genre overlap. The 20-track cap is global per artist, not per genre. The cap was simulated with NumPy seed 42, sorted artist IDs, sorted track IDs within artist, then `StratifiedGroupKFold(n_splits=6, shuffle=True, random_state=42)`. The surviving original train + validation pool contributes 2,567 successful rows; the historical test is not used.

## Provisional artist-group split

Fold 1 is proposed as final evaluation, fold 2 as new validation, and folds 0, 3, 4, and 5 as fresh training. The table shows row counts per genre in each role.

| Role | Tracks | Distinct artists | Electronic | Experimental | Folk | Hip-Hop | Instrumental | International | Pop | Rock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fresh training folds | 1,646 | 218 | 303 | 250 | 184 | 217 | 114 | 123 | 210 | 245 |
| New validation (fold 2) | 416 | 55 | 75 | 62 | 46 | 58 | 31 | 29 | 53 | 62 |
| Fresh final evaluation (fold 1) | 418 | 54 | 79 | 62 | 46 | 53 | 34 | 28 | 56 | 60 |
| **Capped review queue** | **2,480** | **327** | **457** | **374** | **276** | **328** | **179** | **180** | **319** | **367** |

The in-memory simulation asserted: unique track IDs; no pairwise track overlap; no pairwise artist overlap across the six folds; zero candidate-fold artists from the full initial 3,000 artist set; and exact fold-union equality with the capped pool. All passed. It did not create or freeze manifests. The provisional combined dataset would be 5,047 rows: 2,567 historical train+validation successes + 2,480 capped fresh review-queue tracks. Before final evaluation, candidate/audio failures could reduce this count.

If NonCommercial labels are not acceptable, the metadata screen falls to 904 tracks / 101 artists before the cap and 815 / 101 after it; six artist-group folds range from 124 to 149 tracks and several folds lack a genre. The original 400–800 final-evaluation goal is then not feasible under this screen. The CC0 plus Public Domain-label subset is only 89 tracks / 5 artists, has only Experimental, Instrumental, Pop, and Rock, and cannot support an eight-class split.

## Assertions required before any future manifest is approved

```text
assert no duplicate track_id within each split
assert train_track_ids, val_track_ids, eval_track_ids are pairwise disjoint
assert train_artist_ids, val_artist_ids, eval_artist_ids are pairwise disjoint
assert all_fresh_artist_ids is disjoint from all_initial_3000_artist_ids
assert every selected track has license_review_status == "cleared_for_research"
assert every selected track has audio_extraction_status == "success"
assert the saved per-genre track/artist counts equal the reviewed manifest summary
assert all eight genres are represented in every intended evaluation role
assert final_eval_artist_ids are absent from all tuning/selection inputs and logs
```

For model comparisons, if an extraction fails, retain the attempt and error. Compare E1/E2/E3 on an identical successful-track intersection, report intended/attempted/successful counts by split and genre, and do not silently replace failed tracks. The evaluation artist IDs and labels remain locked until the model/configuration is frozen.

Sources: local `fma_selected_3000.csv`, `fma_selection_summary.json`, `fma_train.csv`, `fma_val.csv`, `fma_test.csv`, and FMA `tracks.csv`; calculations were run with the project `.venv`'s NumPy 2.5.5 and scikit-learn 1.9.1. No candidate audio was downloaded or validated.
