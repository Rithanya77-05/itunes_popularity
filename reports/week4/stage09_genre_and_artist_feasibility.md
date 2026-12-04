# ArtistPulse Stage 0.9 — Genre and Artist Feasibility

**Review date:** 2026-11-29  
**Source pin:** `cafd8e20c265ed84f1e61f1c875327971f43a62f` in the official MTG-Jamendo repository. No metadata or audio files were downloaded, no local counts were computed, and no split was created.

## Verified eight-tag marginals

The official pinned [`genre.tsv`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv) has the following exact values. `artists` counts distinct source artist IDs for each tag; it does not mean disjoint artists between tag rows.

| Proposed source tag | Tracks with tag | Distinct artist IDs with tag |
|---|---:|---:|
| `electronic` | 16,480 | 1,546 |
| `rock` | 6,865 | 1,019 |
| `pop` | 7,805 | 993 |
| `experimental` | 3,941 | 598 |
| `classical` | 5,602 | 567 |
| `jazz` | 2,371 | 402 |
| `folk` | 2,498 | 347 |
| `hiphop` | 2,657 | 335 |

**Population represented:** `raw_30s_cleantags_50artists`, which the pinned README reports as 55,609 tracks. The separate published split-compatible set is reported as 55,525 tracks. Neither number is the final eligible project cohort.

## What the counts do and do not establish

- The numbers above establish substantial **per-tag marginal** track and artist counts before project-specific filtering.
- MTG-Jamendo is an auto-tagging resource. The pinned README’s example track carries three genre tags (`easylistening`, `downtempo`, and `chillout`); the loader represents genre tags as a set. The pinned split code also loads all row tags as a set.
- The supplied `genre.tsv` reports only each tag’s marginal counts. It does not provide pairwise overlap counts among the eight proposed tags, counts of tracks with exactly one proposed tag, or counts of artists that have only one proposed tag.
- Consequently, summing tag rows or treating the table as eight disjoint classes would be invalid. Exact proposed-tag intersections and exclusive-label support are **not verified** here. They require a later authorized audit of the pinned metadata, with no arbitrary tag precedence.
- Artists may have multiple tracks and multiple tags. The per-tag artist totals may overlap, so they cannot be summed as a count of unique eligible artists across the whole experiment.

## Artist-disjoint behavior in official code

The pinned [`scripts/data_split.py`](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/data_split.py) states that its purpose is to keep tracks from the same artist in one split. The implementation:

1. Reads each track’s artist identifier into `track_to_artist` and collects `artist_to_tracks`.
2. Shuffles the list of artist identifiers, then assigns artist IDs to train, test, or validation slices using the configured ratios (default `60-20-20`).
3. Maps tracks whose artist IDs were assigned to a split to that artist's partition.
4. Builds per-tag artist and track counts and removes tags below minimum thresholds (default artist thresholds `10-5-5`, track thresholds `40-20-20`).
5. Keeps a common tag vocabulary across the partitions and writes the outputs.

**Conclusion:** in a successful invocation, each assigned ID is placed in at most one partition, so tracks sharing that ID do not cross train/test/validation. This is an artist-ID-level guarantee, not an independent identity-resolution guarantee: two IDs for the same real-world artist, missing IDs, aliases, collaborations, or duplicate recordings under different metadata IDs require separate checking. There is also a rounding edge case: `_split_artists` uses `ceil` for each partition size. For populations where the rounded sizes sum to more than the number of artists, the final slice is short and some IDs are not assigned; downstream `split_groundtruth` indexes `artist_splits` for every artist, so that input may raise a `KeyError` instead of producing complete partitions. A future invocation must verify successful completion, total artist coverage, and pairwise disjointness rather than relying on the code’s stated intent alone.

The code calls `random.shuffle` and does not set a seed. Therefore the algorithm does **not** guarantee the same split assignment across runs or a seed-42 split. The published split folders should be treated as versioned source artifacts and independently checked before use; they do not prove eligibility after rights filtering.

## Multi-label versus mutually exclusive task

### Multi-label

This matches the source structure. A recording may carry several genre tags, and the official task is music auto-tagging. A defensible eight-label experiment can preserve the eight source tags directly, subject to a future metadata-level count and rights audit. Report per-label support and multi-label metrics (e.g. per-label precision/recall/F1 and macro/micro F1), not ordinary single-label accuracy.

### Mutually exclusive eight-class

The source statistics do not show whether enough tracks have exactly one of the eight selected tags. No exclusive class totals or artist counts are verified. A single-label version is only feasible after filtering or independently adjudicating primary genres and recalculating per-class track and artist counts. Do not force exclusivity by assigning a priority order to tags.

### Artist feasibility conclusion

Before rights and intersection filtering, the smallest proposed marginal is `hiphop` at 2,657 tracks and 335 artist IDs. This is a positive structural signal, not proof that 335 disjoint eligible artist groups remain in each role or that all eight labels have adequate support. The lower bound, artist allocation, track support, label intersections, and recording-level licensing must be rechecked on the actual approved metadata cohort before freezing any split.

## Recommended acceptance checks for a future, approved audit

1. Preserve the pinned source commit and hashes for every metadata file used.
2. Report counts for each tag and every multi-label intersection relevant to the task, including exact-one-of-eight support if single-label classification is considered.
3. Count distinct artist IDs per class and partition; also audit missing IDs, duplicated recordings, and known aliases where reliable evidence exists.
4. Assign whole artist-ID groups, then test pairwise artist and track disjointness.
5. Apply track-level audio rights and eligibility filters before committing to class feasibility.
6. Lock the final evaluation artist groups before model selection.

These checks are future requirements only; this Stage 0.9 review did not execute them or create a dataset/split.

## Assumptions and unresolved evidence

**Assumptions:** source `ARTIST_ID` is the minimum grouping key; project use is non-commercial research unless otherwise authorized.

**Unresolved:** exact cross-tag intersections; exclusive eight-class track/artist counts; eligible counts after per-track rights review; identity resolution beyond source IDs; and deterministic seed-42 split results.

## Sources

- [Pinned official README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md)
- [Pinned official genre statistics](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv)
- [Pinned official split-generation source](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/data_split.py)
- [Pinned GitHub commit API record](https://api.github.com/repos/MTG/mtg-jamendo-dataset/commits/cafd8e20c265ed84f1e61f1c875327971f43a62f)
