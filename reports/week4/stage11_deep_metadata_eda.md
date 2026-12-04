# Stage 1.1 — Deep Metadata EDA

**Analysis date:** 2026-11-29  
**Pinned MTG-Jamendo commit:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`  
**Scope:** Metadata only. No audio, features, embeddings, model training, alternative splits, or license clearance was performed.

## Input verification and methods

All four TSVs were present, exactly matched the acquisition-manifest sizes and SHA-256 values, and their immutable URLs contained the pinned commit. Split filenames and URLs were verified as official split-0 train, validation, and test files. The parser reads the first five fixed fields and every remaining tab-separated field as a tag, matching the pinned MTG-Jamendo loader’s variable-width `row[5:]` representation. Comma-separated tag values are expanded into category-prefixed tags; no input rows were repaired or dropped.

### Input files

| File | Bytes | SHA-256 | Pinned source URL |
| --- | --- | --- | --- |
| `autotagging-test.tsv` | 1,611,903 | `c80e43416e89afc0b2656848e9d4d6f076ca0426003d7e0148ac8cdc6254d366` | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-test.tsv` |
| `autotagging-train.tsv` | 4,461,782 | `3b6766ee0a0aea01fa2c2c34769cb3873c0adc04378bba35912edad37077f42b` | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-train.tsv` |
| `autotagging-validation.tsv` | 1,680,437 | `b93639bc4f716148e7a41e35e9a1d73058a0b9e65c1cc723b66e9e72726072a7` | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-validation.tsv` |
| `raw_30s_cleantags_50artists.tsv` | 7,807,534 | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/raw_30s_cleantags_50artists.tsv` |

Source rows were audited with exact tag sets. For each genre, track counts include each matching track once; artist counts count distinct source `ARTIST_ID`s. Track-per-artist metrics are over artists bearing that label and tracks bearing that label. Concentration top-k shares use `ceil(k × number of artists)` artists, sorted by descending label-bearing track contribution. HHI is `sum((artist track share)^2)`, with effective artists `1 / HHI`. Pairwise track rate is the fraction of all source tracks carrying both labels; conditional rates use the row/column label counts; Jaccard is intersection divided by union. No artist identifiers were used as predictive features.

## Dataset and genre distribution

The source contains **55,609 tracks**, **3,565 distinct artists**, and **39,532 tracks with at least one selected genre**. Of the source artists, **3,034** have at least one selected genre; **1,513** have tracks bearing more than one selected genre across their catalog.

| Genre | Tracks | Artists | Tracks/artist mean | Median | Min | Max | Top 1% | Top 5% | Top 10% | HHI | Effective artists |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Electronic | 16,480 | 1,546 | 10.66 | 4.0 | 1 | 301 | 15.55% | 37.49% | 52.95% | 0.00319 | 313.6 |
| Pop | 7,805 | 993 | 7.86 | 3.0 | 1 | 210 | 14.72% | 35.43% | 49.62% | 0.00453 | 220.6 |
| Rock | 6,865 | 1,019 | 6.74 | 4.0 | 1 | 139 | 12.75% | 30.18% | 44.05% | 0.00342 | 292.5 |
| Classical | 5,602 | 567 | 9.88 | 3.0 | 1 | 185 | 14.21% | 40.25% | 55.32% | 0.00841 | 118.8 |
| Experimental | 3,941 | 598 | 6.59 | 2.0 | 1 | 506 | 28.60% | 47.17% | 57.95% | 0.02485 | 40.2 |
| Hip-Hop | 2,657 | 335 | 7.93 | 3.0 | 1 | 442 | 23.60% | 41.70% | 55.10% | 0.03444 | 29.0 |
| Folk | 2,498 | 347 | 7.20 | 3.0 | 1 | 171 | 19.30% | 41.51% | 53.92% | 0.01662 | 60.2 |
| Jazz | 2,371 | 402 | 5.90 | 2.0 | 1 | 217 | 24.00% | 44.58% | 56.68% | 0.02033 | 49.2 |

Tracks per source artist overall: mean **15.60**, median **7.0**, minimum **1**, maximum **548**; **611** artists have one source track.

Genre counts are not mutually exclusive. Rock and pop have the most overlap by distinct artist IDs (see pair table); top-contributing artists should not be mistaken for independent samples. The smallest marginal artist pools are Hip-Hop (335) and Folk (347); their concentration and held-out artist counts warrant per-label reporting. The official split is artist-ID-disjoint, but source IDs do not resolve aliases or duplicate real-world identities.

## Multi-label cardinality and combinations

| Selected genres on track | Tracks |
| --- | --- |
| 0 | 16,077 |
| 1 | 31,700 |
| 2 | 7,046 |
| 3 | 719 |
| 4 | 65 |
| 5 | 2 |
| 6 | 0 |
| 7 | 0 |
| 8 | 0 |

Zero selected labels: **16,077**. Exactly one: **31,700**. Exactly two: **7,046**. Three or more: **786**. All eight selected labels: **0**.

### Most frequent exact combinations

| Selected-label combination | Tracks |
| --- | --- |
| Electronic | 12,108 |
| Classical | 4,963 |
| Rock | 4,207 |
| Pop | 4,128 |
| Electronic + Experimental | 1,805 |
| Hip-Hop | 1,704 |
| Folk | 1,597 |
| Experimental | 1,519 |
| Jazz | 1,474 |
| Pop + Rock | 1,453 |
| Electronic + Pop | 970 |
| Folk + Pop | 388 |
| Electronic + Hip-Hop | 376 |
| Electronic + Rock | 295 |
| Classical + Electronic | 231 |

## Pairwise genre relationships

| Pair | Tracks with both | P(both) | P(right | left) | P(left | right) | Track Jaccard | Artists with both labels | Shared artists only across separate tracks | Share of shared artists only across tracks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Electronic / Experimental | 2,046 | 3.68% | 12.42% | 51.92% | 0.1113 | 428 | 100 | 23.36% |
| Rock / Pop | 1,836 | 3.30% | 26.74% | 23.52% | 0.1431 | 491 | 153 | 31.16% |
| Electronic / Pop | 1,301 | 2.34% | 7.89% | 16.67% | 0.0566 | 427 | 160 | 37.47% |
| Pop / Folk | 569 | 1.02% | 7.29% | 22.78% | 0.0585 | 210 | 99 | 47.14% |
| Electronic / Rock | 554 | 1.00% | 3.36% | 8.07% | 0.0243 | 345 | 177 | 51.30% |
| Electronic / Hip-Hop | 525 | 0.94% | 3.19% | 19.76% | 0.0282 | 179 | 77 | 43.02% |
| Rock / Folk | 362 | 0.65% | 5.27% | 14.49% | 0.0402 | 190 | 99 | 52.11% |
| Electronic / Classical | 261 | 0.47% | 1.58% | 4.66% | 0.0120 | 292 | 211 | 72.26% |
| Jazz / Hip-Hop | 253 | 0.45% | 10.67% | 9.52% | 0.0530 | 62 | 36 | 58.06% |
| Rock / Experimental | 226 | 0.41% | 3.29% | 5.73% | 0.0214 | 173 | 100 | 57.80% |
| Electronic / Jazz | 218 | 0.39% | 1.32% | 9.19% | 0.0117 | 189 | 124 | 65.61% |
| Pop / Jazz | 194 | 0.35% | 2.49% | 8.18% | 0.0194 | 170 | 108 | 63.53% |
| Pop / Hip-Hop | 160 | 0.29% | 2.05% | 6.02% | 0.0155 | 105 | 60 | 57.14% |
| Experimental / Hip-Hop | 154 | 0.28% | 3.91% | 5.80% | 0.0239 | 74 | 43 | 58.11% |
| Classical / Jazz | 135 | 0.24% | 2.41% | 5.69% | 0.0172 | 134 | 97 | 72.39% |
| Pop / Experimental | 131 | 0.24% | 1.68% | 3.32% | 0.0113 | 171 | 126 | 73.68% |
| Rock / Jazz | 129 | 0.23% | 1.88% | 5.44% | 0.0142 | 157 | 114 | 72.61% |
| Experimental / Jazz | 103 | 0.19% | 2.61% | 4.34% | 0.0166 | 106 | 74 | 69.81% |
| Experimental / Classical | 89 | 0.16% | 2.26% | 1.59% | 0.0094 | 137 | 100 | 72.99% |
| Pop / Classical | 83 | 0.15% | 1.06% | 1.48% | 0.0062 | 204 | 166 | 81.37% |
| Classical / Folk | 73 | 0.13% | 1.30% | 2.92% | 0.0091 | 107 | 80 | 74.77% |
| Electronic / Folk | 42 | 0.08% | 0.25% | 1.68% | 0.0022 | 132 | 113 | 85.61% |
| Rock / Classical | 42 | 0.08% | 0.61% | 0.75% | 0.0034 | 174 | 149 | 85.63% |
| Rock / Hip-Hop | 40 | 0.07% | 0.58% | 1.51% | 0.0042 | 78 | 59 | 75.64% |
| Experimental / Folk | 38 | 0.07% | 0.96% | 1.52% | 0.0059 | 76 | 61 | 80.26% |
| Jazz / Folk | 29 | 0.05% | 1.22% | 1.16% | 0.0060 | 98 | 82 | 83.67% |
| Classical / Hip-Hop | 12 | 0.02% | 0.21% | 0.45% | 0.0015 | 51 | 46 | 90.20% |
| Folk / Hip-Hop | 8 | 0.01% | 0.32% | 0.30% | 0.0016 | 35 | 32 | 91.43% |

The last pairwise column counts artists whose catalog has both tags but who have no single track carrying that pair; it distinguishes catalog-level artist overlap from same-track co-labeling. The matrix heatmap uses track-level Jaccard, not raw counts, so the pair relationships are comparable across label prevalence.

## Artist concentration

| Genre | Top 1% artist share | Top 5% artist share | Top 10% artist share | HHI (0–1) | Effective artists |
| --- | --- | --- | --- | --- | --- |
| Electronic | 15.55% | 37.49% | 52.95% | 0.00319 | 313.6 |
| Pop | 14.72% | 35.43% | 49.62% | 0.00453 | 220.6 |
| Rock | 12.75% | 30.18% | 44.05% | 0.00342 | 292.5 |
| Classical | 14.21% | 40.25% | 55.32% | 0.00841 | 118.8 |
| Experimental | 28.60% | 47.17% | 57.95% | 0.02485 | 40.2 |
| Hip-Hop | 23.60% | 41.70% | 55.10% | 0.03444 | 29.0 |
| Folk | 19.30% | 41.51% | 53.92% | 0.01662 | 60.2 |
| Jazz | 24.00% | 44.58% | 56.68% | 0.02033 | 49.2 |

HHI is a concentration diagnostic, not a threshold for declaring a label unusable. High top-k shares / HHI reduce the effective number of independent artist contributions even when marginal track totals are large. Generalization must be measured on unseen artists; all eight labels have artist support in each official split, with the narrowest support and low-count combinations reported in the split comparison.

## Official split quality

Pairwise track overlap is zero for train/validation/test, and pairwise artist-ID overlap is zero. Split tracks all map to the same source artist ID; no split track is absent from source metadata. The official split union has **55,525 tracks**; **84** source tracks are absent. Those omissions have no tags in the emitted split vocabulary (as documented in Stage 1.0); the selected-label design cohorts are restricted to official split membership.

For each genre, split cells are positive tracks / distinct positive artists / prevalence as a percent of that split’s track count.

| Genre | Train tracks / artists / prevalence | Validation tracks / artists / prevalence | Test tracks / artists / prevalence | Max split range |
| --- | --- | --- | --- | --- |
| Electronic | 10,034 / 932 / 30.54% | 2,921 / 303 / 26.31% | 3,525 / 311 / 30.48% | 4.22 pp |
| Pop | 4,523 / 611 / 13.76% | 1,621 / 198 / 14.60% | 1,661 / 184 / 14.36% | 0.84 pp |
| Rock | 3,995 / 608 / 12.16% | 1,499 / 194 / 13.50% | 1,371 / 217 / 11.85% | 1.65 pp |
| Classical | 3,361 / 334 / 10.23% | 1,277 / 125 / 11.50% | 964 / 108 / 8.34% | 3.17 pp |
| Experimental | 2,099 / 341 / 6.39% | 696 / 137 / 6.27% | 1,146 / 120 / 9.91% | 3.64 pp |
| Hip-Hop | 1,200 / 193 / 3.65% | 808 / 59 / 7.28% | 649 / 83 / 5.61% | 3.63 pp |
| Folk | 1,399 / 203 / 4.26% | 409 / 67 / 3.68% | 690 / 77 / 5.97% | 2.28 pp |
| Jazz | 1,296 / 225 / 3.94% | 631 / 94 / 5.68% | 444 / 83 / 3.84% | 1.85 pp |

### Prevalence differences

| Genre | Train | Validation | Validation − train | Test | Test − train |
| --- | --- | --- | --- | --- | --- |
| Electronic | 30.54% | 26.31% | -4.22 pp | 30.48% | -0.06 pp |
| Pop | 13.76% | 14.60% | +0.84 pp | 14.36% | +0.60 pp |
| Rock | 12.16% | 13.50% | +1.35 pp | 11.85% | -0.30 pp |
| Classical | 10.23% | 11.50% | +1.27 pp | 8.34% | -1.89 pp |
| Experimental | 6.39% | 6.27% | -0.12 pp | 9.91% | +3.52 pp |
| Hip-Hop | 3.65% | 7.28% | +3.63 pp | 5.61% | +1.96 pp |
| Folk | 4.26% | 3.68% | -0.57 pp | 5.97% | +1.71 pp |
| Jazz | 3.94% | 5.68% | +1.74 pp | 3.84% | -0.10 pp |

### Split cardinality and co-occurrence

| Split | Tracks | Artists | Track counts by selected-label cardinality (0–8) |
| --- | --- | --- | --- |
| Train | 32,859 | 2,139 | 0: 9,811 ; 1: 18,679 ; 2: 3,919 ; 3: 411 ; 4: 38 ; 5: 1 ; 6: 0 ; 7: 0 ; 8: 0 |
| Validation | 11,101 | 713 | 0: 3,124 ; 1: 6,242 ; 2: 1,593 ; 3: 134 ; 4: 8 ; 5: 0 ; 6: 0 ; 7: 0 ; 8: 0 |
| Test | 11,565 | 713 | 0: 3,058 ; 1: 6,779 ; 2: 1,534 ; 3: 174 ; 4: 19 ; 5: 1 ; 6: 0 ; 7: 0 ; 8: 0 |

Top split-specific pairwise co-occurrences (counts, with within-split Jaccard) are:

| Split | Five most frequent selected-label pairs |
| --- | --- |
| Train | Electronic + Experimental: 1,212 (J=0.111); Rock + Pop: 1,032 (J=0.138); Electronic + Pop: 750 (J=0.054); Electronic + Rock: 340 (J=0.025); Pop + Folk: 303 (J=0.054) |
| Validation | Rock + Pop: 418 (J=0.155); Electronic + Experimental: 324 (J=0.098); Electronic + Pop: 209 (J=0.048); Electronic + Hip-Hop: 203 (J=0.058); Jazz + Hip-Hop: 201 (J=0.162) |
| Test | Electronic + Experimental: 510 (J=0.123); Rock + Pop: 386 (J=0.146); Electronic + Pop: 342 (J=0.071); Pop + Folk: 177 (J=0.081); Electronic + Rock: 136 (J=0.029) |

The eight labels are present in every split. Rare combinations, especially those involving multiple low-support labels, can yield unstable per-combination metrics; avoid treating a tiny joint cell as a well-powered independent evaluation stratum. Do not rebalance or move tracks across the official artist partitions.

## Visualizations

- [artist_concentration.png](visualizations/stage11/artist_concentration.png)
- [genre_artist_counts.png](visualizations/stage11/genre_artist_counts.png)
- [genre_cooccurrence_heatmap.png](visualizations/stage11/genre_cooccurrence_heatmap.png)
- [genre_track_counts.png](visualizations/stage11/genre_track_counts.png)
- [label_cardinality_distribution.png](visualizations/stage11/label_cardinality_distribution.png)
- [split_label_prevalence.png](visualizations/stage11/split_label_prevalence.png)

## Limitations

- Labels are dataset tags, not adjudicated exhaustive genre truth; multi-label overlap is retained.
- Artist disjointness is by recorded `ARTIST_ID` only; alias, collaboration, and duplicate-recording resolution was not attempted.
- Counts describe metadata, not audio-readable, rights-cleared, or experimentally usable tracks.
- Track durations are rounded metadata values; bitrate and per-recording audio size are not recorded in these files.
- The acquisition is metadata-only under the stated non-commercial research terms. Track-level audio license review and separate approval remain mandatory.
