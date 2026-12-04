# Stage 1.1 — Multi-label Dataset Design Comparison

**Pinned source:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`. Counts below are computed from the hash-verified Stage 1.0 source metadata and official split-0 files. Cohorts are restricted to tracks represented in the official split union; no split assignments were changed.

## Candidate designs

| Design / cohort | Tracks | Distinct artists | Train / validation / test tracks | Per-label track range | Per-label artist range | Sum of per-label positives |
| --- | --- | --- | --- | --- | --- | --- |
| A — At least one selected label | 39,532 | 3,034 | 23,048 / 7,977 / 8,507 | 2,371–16,480 | 335–1,546 | 48,219 |
| B — One or two selected labels | 38,746 | 3,018 | 22,598 / 7,835 / 8,313 | 2,225–15,960 | 322–1,515 | 45,792 |
| B — One to three selected labels | 39,465 | 3,032 | 23,009 / 7,969 / 8,487 | 2,354–16,427 | 333–1,543 | 47,949 |
| B — Exactly one selected label | 31,700 | 2,788 | 18,679 / 6,242 / 6,779 | 1,474–12,108 | 238–1,281 | 31,700 |
| C — Mutually exclusive eight-class subset | 31,700 | 2,788 | 18,679 / 6,242 / 6,779 | 1,474–12,108 | 238–1,281 | 31,700 |

“Sum of per-label positives” can exceed cohort size when the design retains multi-label examples. The per-label track/artist ranges are a quick coverage/imbalance summary, not a replacement for the class-specific table below. Designs B (exactly one) and C have identical membership under the user’s definition: both retain exactly one of the eight selected tags. C gives that cohort a mutually exclusive eight-class interpretation rather than a multi-label interpretation.

### Design A — all tracks with at least one selected genre

This keeps every selected-label example and preserves the native overlap. It has the maximum coverage (**39,532 tracks, 3,034 artists**) and includes sparse high-cardinality cases. Its limitations are label prevalence imbalance, ambiguity in uploader-applied labels, and some combinations with very few examples. A multi-label learner can retain these rather than forcing a single primary class.

### Design B — controlled cardinality

| Cardinality rule | Tracks | Distinct artists | Main trade-off |
|---|---:|---:|---|
| Exactly one selected label | 31,700 | 2,788 | Cleanest selected-label target, but discards every overlap. |
| One or two selected labels | 38,746 | 3,018 | Excludes only 3+ label tail while retaining common overlaps. |
| One to three selected labels | 39,465 | 3,032 | Retains the 3-label cases but excludes 4+ labels. |

These are sensitivity cohorts, not an automatic recommendation to discard the excluded rows. The 3+ tail and frequent exact combinations are documented in the EDA report. If a capped-cardinality experiment is later needed for annotation or metric stability, compare it with Design A on the same official artist partitions and report exclusions.

### Design C — mutually exclusive eight-class subset

The exact-one-selected-label cohort contains **31,700 tracks** from **2,788 artists**. Its class distribution is:

| Exclusive label | Tracks | Artists |
| --- | --- | --- |
| Electronic | 12,108 | 1,281 |
| Pop | 4,128 | 692 |
| Rock | 4,207 | 746 |
| Classical | 4,963 | 481 |
| Experimental | 1,519 | 293 |
| Hip-Hop | 1,704 | 238 |
| Folk | 1,597 | 238 |
| Jazz | 1,474 | 276 |

Track imbalance ratio (largest/smallest class) is **8.21**; artist-count ratio is **5.38**. This filter makes one label unique among the selected eight, but a track may still carry other genre tags outside the selected set. It also narrows the target population and removes all selected-label co-occurrences. It should not be described as a fully adjudicated single-genre ground truth.

## Recommendation

**Primary design: A, all tracks with one or more selected labels, as a multi-label task.** It matches the source annotation structure, retains overlapping labels, preserves all eligible metadata examples already assigned to official splits, and has substantial positive support for all eight labels in each partition. Report per-label support and label-cardinality diagnostics; do not make a single-label conversion by precedence.

Keep Design B (one-or-two labels) as a predeclared sensitivity analysis only if the rare 3+ combinations create a concrete evaluation/annotation problem. Keep Design C as a distinct, narrower single-label benchmark only if that question is scientifically important; disclose its exact filtering rule and label counts. The requested metadata does not establish that class exclusivity corresponds to primary-genre truth.

## Audio acquisition feasibility (counts only)

Metadata-confirmed candidate counts under the current official split assignments are A: **39,532**, B one-or-two: **38,746**, B one-to-three: **39,465**, and C/exactly one: **31,700**. These are counts of metadata candidates, not approved or rights-cleared audio acquisitions.

No storage estimate is supplied: audio encoding bitrate and per-file byte size are absent, and the rounded duration field alone is insufficient to predict storage reliably. Audio acquisition and processing remain blocked on track-level license review, written authorization where needed, and explicit approval. No audio was downloaded.

## Input provenance and limits

All four input hashes, manifest verification, parser method, and source URLs are listed in the [deep metadata EDA](stage11_deep_metadata_eda.md). The files are pinned to `cafd8e20c265ed84f1e61f1c875327971f43a62f`. This comparison does not train a model, calculate model performance, generate new splits, or clear commercial or audio rights.
