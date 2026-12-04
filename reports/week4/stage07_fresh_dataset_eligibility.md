# ArtistPulse Stage 0.7 — Fresh Dataset Eligibility

**Review date:** 2026-11-29. Metadata-only reassessment. No manifest was created/frozen, no audio was downloaded, and no official split or Week 1–3 artifact was changed.

## Candidate construction and verified counts

Starting from FMA Small `tracks.csv`, retain known top-level genres, require artist IDs, exclude every artist in the *initial 3,000-track selection* (including artists of the three invalid tracks), and exclude duplicate/known-invalid track IDs. This yields 4,343 metadata candidates and 481 distinct artists, with no candidate track or artist overlap against the original selection. Candidate audio files are not local; extraction status is therefore unknown for all 4,343.

Counts below are based on local metadata and the Stage 0.6 row-level review. License flags overlap. “Identifiable family” means text resembles an Attribution/Creative Commons, CC0, or Art Libre family; it is not track-level verification. The strict screen is only a conservative planning filter, not rights clearance.

| Genre | All candidates / artists | Non-empty license | Identifiable family text | Human-review queue | Verified potentially suitable | Strict BY-or-CC0 text screen / artists | Excluded by strict screen |
|---|---:|---:|---:|---:|---:|---:|---:|
| Electronic | 562 / 73 | 562 | 562 | 562 | 0 | 167 / 20 | 395 |
| Experimental | 510 / 101 | 510 | 477 | 510 | 0 | 64 / 12 | 446 |
| Folk | 540 / 52 | 535 | 535 | 540 | 0 | 64 / 7 | 476 |
| Hip-Hop | 571 / 33 | 571 | 571 | 571 | 0 | 152 / 10 | 419 |
| Instrumental | 499 / 14 | 499 | 499 | 499 | 0 | 63 / 2 | 436 |
| International | 566 / 51 | 566 | 560 | 566 | 0 | 38 / 3 | 528 |
| Pop | 548 / 56 | 548 | 528 | 548 | 0 | 35 / 4 | 513 |
| Rock | 547 / 109 | 547 | 547* | 547 | 0 | 58 / 13 | 489 |
| **Total** | **4,343 / 481 distinct artists** | **4,338** | **4,285** | **4,343** | **0** | **641 / 70 distinct artists** | **3,702** |

*Identifiable family text includes Attribution/Creative Commons, CC0 and Art Libre labels; the per-genre totals above sum to 4,285 unique candidate tracks. Five records have blank license metadata. The 4,338 non-empty records are `SOURCE_UNVERIFIED` and queued for human review; five blanks are `MISSING_LICENSE`. Zero tracks are verified potentially suitable. Counts and restrictions are detailed in [stage07_fma_license_decision.md](stage07_fma_license_decision.md) and the existing [Stage 0.6 audit](stage06_fma_track_license_audit.md).

## Provisional strict text screen and feasibility

For a conservative commercial-compatible *candidate screen only*, retain recognizable CC BY or CC0 labels with no NC, ND or SA flag; exclude missing/ambiguous labels, Public Domain assertions/Mark, and Art Libre pending verification. This produces 641 tracks from 70 artists. Every one remains source-unverified, so the number **actually cleared** is zero.

Artist counts by genre overlap: the strict screen has only **two Instrumental artists**. It cannot provide Instrumental representation in three artist-disjoint train, validation and final evaluation roles, even before reserving development-only pilot artists. Do not force this split or claim an eight-class result. If ShareAlike were considered conditionally compatible, the broader no-NC/no-ND recognized BY/CC0 text pool is 868 tracks / 99 artists, still unverified; this is not a rights approval or a guarantee of valid three-way per-class representation.

The earlier Stage 0.6 provisional design of 2,477/616/614 is not supported after requiring the stricter text screen and individual source verification. Nor may its proposed split counts be reused as guaranteed counts. The user-proposed 6,274-track total is a planning estimate only; the verified fresh pool is 4,343 metadata candidates before rights and audio eligibility.

## Evidence-backed conclusions

- No candidate track has verified potentially suitable rights status, and none has verified successful audio extraction.
- The strict text screen cannot support all eight genres across three artist-disjoint roles because only two Instrumental artists remain.
- The Stage 0.6 proposed split sizes are not eligible or cleared counts and must not be frozen or copied forward.

## Assumptions

- The strict BY-or-CC0/no-NC/no-ND/no-SA rule is a conservative planning screen only; human review could change row-level eligibility.
- The roughly 6,274-track workload is a prior planning estimate, not the current eligible dataset size.

## Unresolved questions

- Which track-level rights can be verified by an authoritative source and human review?
- What candidate audio can be obtained and successfully decoded after rights approval?
- Does a sufficiently large, artist-disjoint, eight-class pool remain after those checks?

## Recommendation

Do not create a fresh FMA manifest now. To proceed scientifically, first establish track-level source evidence and the intended use with human/legal review, then verify extraction success, then calculate artist-disjoint feasibility from the actually cleared pool. If too few tracks or artists remain, use a separately rights-documented opt-in/artist-authorized dataset or narrow the research question; do not fill counts by assuming permission, duplicating tracks, relaxing artist disjointness, or dropping difficult genres without predeclared rationale.

### Exact assertions for any future manifests

```text
assert no duplicate track_id within or across splits
assert train_track_ids, val_track_ids, eval_track_ids are pairwise disjoint
assert train_artist_ids, val_artist_ids, eval_artist_ids are pairwise disjoint
assert all_new_artist_ids are disjoint from all original benchmark artist_ids
assert every selected track has a recorded, human-reviewed license status
assert every selected track has successful audio extraction status
assert save track and distinct-artist counts by genre and split
assert every intended class has predeclared representation in every role
assert pilot/development artists are disjoint from final-evaluation artists
assert final-evaluation artists/labels are absent from tuning and selection inputs
```

For E1/E2/E3, evaluate on identical successful track IDs and partitions. Log attempted, successful and failed counts by split and genre; retain all failures and do not silently replace a failed track.

## Evidence sources

Local FMA [`tracks.csv`](../../data/raw/fma/fma_metadata/fma_metadata/tracks.csv), original selection/manifests and Stage 0.6 row-level counts; no candidate MP3 is present locally. Recalculation details are in [stage06_fresh_dataset_reassessment.md](stage06_fresh_dataset_reassessment.md). The machine-readable Stage 0.6 license inventory remains unmodified.
