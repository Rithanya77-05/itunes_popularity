# ArtistPulse Stage 1.0 — MTG-Jamendo Dataset Feasibility

**Source:** pinned official metadata commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`  
**Scope:** Metadata-only feasibility and official split audit. No audio processing, feature extraction, modeling, or new split creation occurred.

## Dataset and official split coverage

The acquired source metadata contains **55,609 unique tracks and 3,565 distinct source artist IDs**. The pinned official split-0 files contain 32,859 train tracks / 2,139 artists, 11,565 test tracks / 713 artists, and 11,101 validation tracks / 713 artists. The split sets have no pairwise track or artist-ID overlap; every split track exists in the source metadata with the same artist ID.

The official split union contains 55,525 source tracks. The remaining 84 source rows have no tags in the emitted split vocabulary and are omitted by the official tag/common-vocabulary filtering. The audit did not create or alter any assignment. See the [integrity report](stage10_metadata_integrity_audit.md) for all 84 IDs and reasons.

## Eight proposed genre labels

The labels below use the exact source tag strings (the `genre---` prefix is shown in this table). Track and artist values are computed from the acquired source TSV; all eight track/artist marginal counts match the pinned official `genre.tsv`.

| Exact source tag | Source tracks | Source artists | Train tracks / artists | Validation tracks / artists | Test tracks / artists |
|---|---:|---:|---:|---:|---:|
| `genre---electronic` | 16,480 | 1,546 | 10,034 / 932 | 2,921 / 303 | 3,525 / 311 |
| `genre---rock` | 6,865 | 1,019 | 3,995 / 608 | 1,499 / 194 | 1,371 / 217 |
| `genre---pop` | 7,805 | 993 | 4,523 / 611 | 1,621 / 198 | 1,661 / 184 |
| `genre---experimental` | 3,941 | 598 | 2,099 / 341 | 696 / 137 | 1,146 / 120 |
| `genre---classical` | 5,602 | 567 | 3,361 / 334 | 1,277 / 125 | 964 / 108 |
| `genre---jazz` | 2,371 | 402 | 1,296 / 225 | 631 / 94 | 444 / 83 |
| `genre---folk` | 2,498 | 347 | 1,399 / 203 | 409 / 67 | 690 / 77 |
| `genre---hiphop` | 2,657 | 335 | 1,200 / 193 | 808 / 59 | 649 / 83 |

All eight proposed labels occur in train, validation, and test. Counts within a split are tag-bearing records and are not mutually exclusive; the same track can contribute to multiple rows.

## Multi-label distribution

| Number of the eight selected tags on a track | Track count |
|---:|---:|
| 0 | 16,077 |
| 1 | 31,700 |
| 2 | 7,046 |
| 3 | 719 |
| 4 | 65 |
| 5 | 2 |
| 6–8 | 0 |

Thus **7,832 tracks (14.08%) carry multiple selected genre tags**, and **16,077 (28.91%) carry none of the eight selected tags**. “None” means none of these eight; those tracks can still carry other genre, instrument, or mood/theme tags. There are 3,034 artists with at least one selected tag; 1,513 artists have tracks spanning more than one selected tag, and 531 source artists have no track with any of the eight selected tags.

### Track-level genre co-occurrence matrix

Each off-diagonal cell counts tracks carrying both row and column tags. Diagonal cells are the per-tag track counts. Labels are shortened only for display; their exact values are the eight `genre---...` labels above.

|  | electronic | rock | pop | experimental | classical | jazz | folk | hiphop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| electronic | 16,480 | 554 | 1,301 | 2,046 | 261 | 218 | 42 | 525 |
| rock | 554 | 6,865 | 1,836 | 226 | 42 | 129 | 362 | 40 |
| pop | 1,301 | 1,836 | 7,805 | 131 | 83 | 194 | 569 | 160 |
| experimental | 2,046 | 226 | 131 | 3,941 | 89 | 103 | 38 | 154 |
| classical | 261 | 42 | 83 | 89 | 5,602 | 135 | 73 | 12 |
| jazz | 218 | 129 | 194 | 103 | 135 | 2,371 | 29 | 253 |
| folk | 42 | 362 | 569 | 38 | 73 | 29 | 2,498 | 8 |
| hiphop | 525 | 40 | 160 | 154 | 12 | 253 | 8 | 2,657 |

### Artist overlap matrix

Each off-diagonal cell counts distinct `ARTIST_ID`s that have at least one track bearing each of the two labels; an artist can overlap even when the two tags occur on different tracks. Diagonal cells are distinct artists for the label.

|  | electronic | rock | pop | experimental | classical | jazz | folk | hiphop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| electronic | 1,546 | 345 | 427 | 428 | 292 | 189 | 132 | 179 |
| rock | 345 | 1,019 | 491 | 173 | 174 | 157 | 190 | 78 |
| pop | 427 | 491 | 993 | 171 | 204 | 170 | 210 | 105 |
| experimental | 428 | 173 | 171 | 598 | 137 | 106 | 76 | 74 |
| classical | 292 | 174 | 204 | 137 | 567 | 134 | 107 | 51 |
| jazz | 189 | 157 | 170 | 106 | 134 | 402 | 98 | 62 |
| folk | 132 | 190 | 210 | 76 | 107 | 98 | 347 | 35 |
| hiphop | 179 | 78 | 105 | 74 | 51 | 62 | 35 | 335 |

## Mutually exclusive eight-class feasibility

Two metadata-only filters illustrate the distinction:

1. **Exactly one of the selected eight tags:** 31,700 tracks. Per-tag track/artist counts are: electronic 12,108 / 1,281; rock 4,207 / 746; pop 4,128 / 692; experimental 1,519 / 293; classical 4,963 / 481; jazz 1,474 / 276; folk 1,597 / 238; hiphop 1,704 / 238. This makes a derived single-label task technically possible among the selected labels, but a track may still carry other, non-selected genre tags.
2. **Exactly one genre tag in the full source taxonomy, and it is one of the selected eight:** 6,865 tracks. Counts by tag (tracks / artists): electronic 2,346 / 436; rock 637 / 178; pop 891 / 232; experimental 295 / 43; classical 1,745 / 181; jazz 355 / 72; folk 149 / 44; hiphop 447 / 76. This stricter pool is thin in experimental and folk artist support; in official test/validation, some strict-label classes have only 10–12 artists.

The source labels are uploader-applied tags, not adjudicated mutually exclusive ground truth. Therefore the metadata supports constructing a single-label subset, but does not make that subset the scientifically preferred formulation. Exact-one-of-eight filtering also narrows the target population and should be documented if chosen.

**Recommendation:** begin with multi-label classification, preserving the eight labels and their overlaps. This is the native annotation structure and all eight labels have substantial support in each official split. Do not convert to a mutually exclusive taxonomy by precedence. A separately filtered single-label baseline could be considered later, with its narrower population and residual tag ambiguity stated explicitly.

## Artist track distribution

Across 3,565 source artists, the number of metadata tracks per artist has minimum 1, median 7, mean 15.60, and maximum 548; 611 artists have one track. This is a highly uneven distribution and underscores why tracks must not be treated as independent artist groups. The official split audit found zero artist-ID overlap across its three partitions.

## Mood/theme coverage (descriptive only)

The source metadata has **59 distinct mood/theme tags**, appearing on **18,486 tracks (33.24%)** from **1,533 artists**. The ten most frequent by track count are:

| Exact source tag | Tracks | Artists |
|---|---:|---:|
| `mood/theme---happy` | 1,657 | 266 |
| `mood/theme---film` | 1,502 | 201 |
| `mood/theme---energetic` | 1,357 | 254 |
| `mood/theme---relaxing` | 1,350 | 241 |
| `mood/theme---emotional` | 1,271 | 187 |
| `mood/theme---melodic` | 1,213 | 232 |
| `mood/theme---dark` | 1,202 | 252 |
| `mood/theme---epic` | 982 | 183 |
| `mood/theme---dream` | 951 | 215 |
| `mood/theme---love` | 909 | 272 |

This is a coverage/count audit only; no mood prediction task was designed.

## Overall feasibility and blockers

- **Multi-label metadata experiment:** supported by the actual acquired labels, co-occurrence counts, and non-overlapping official artist partitions. This is a metadata feasibility conclusion only.
- **Mutually exclusive eight-class experiment:** technically possible after explicit filtering, but stricter single-genre support is weak for some classes and the labels remain uploader tags. Not recommended as the default.
- **Later audio feature experiment:** not approved by this audit. It remains blocked on track-level audio licensing and separate explicit audio approval. No audio was acquired.
- **Commercial use or artifact distribution:** no clearance is claimed. Metadata is CC BY-NC-SA 4.0 and non-commercial research/academic use only under the repository statement; audio licenses vary per track; embedding and trained-weight distribution remain unresolved.
- **Metadata anomalies:** the 47 stored `DURATION=30.0` values and 84 official split omissions are documented in the integrity report. Neither was silently discarded or reassigned.

**Stage 1.0 conclusion:** the acquired metadata passes integrity checks and supports proceeding to metadata analysis. Continue to treat the dataset as separate from the historical FMA benchmark and preserve the official split assignments unchanged.

## Sources

- Local acquired source: `data/mtg_jamendo/metadata/raw/raw_30s_cleantags_50artists.tsv`
- Local official split files and hashes: `data/mtg_jamendo/metadata/raw/`
- [Pinned official tag statistics](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv)
- [Pinned official split-0 files](https://github.com/MTG/mtg-jamendo-dataset/tree/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0)
- [Pinned README and license statement](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md)
