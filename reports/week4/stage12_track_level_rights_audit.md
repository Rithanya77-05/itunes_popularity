# Stage 1.2 — Track-Level Rights Audit

**Audit date:** 2026-11-29  
**Scope:** All current Design A metadata candidates (at least one of the eight selected genres); metadata-only. No audio was acquired or processed.

## Methods and input integrity

Before parsing, the four existing TSVs were verified against `acquisition_manifest.json`: all existed, their SHA-256 values and sizes matched, URLs were immutable at commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`, and split filenames/URLs identified official split-0 train, validation and test. Track records were read using the existing Stage 1.1 `read_tracks` parser, which reads the first five fixed fields and all remaining fields as tags, including comma-expanded tags. Duplicate track IDs, source-to-split artist mismatches, and multi-split membership cause the audit to stop with an error.

| Input file | SHA-256 | Bytes | Pinned source |
| --- | --- | --- | --- |
| `autotagging-test.tsv` | `c80e43416e89afc0b2656848e9d4d6f076ca0426003d7e0148ac8cdc6254d366` | 1611903 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-test.tsv` |
| `autotagging-train.tsv` | `3b6766ee0a0aea01fa2c2c34769cb3873c0adc04378bba35912edad37077f42b` | 4461782 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-train.tsv` |
| `autotagging-validation.tsv` | `b93639bc4f716148e7a41e35e9a1d73058a0b9e65c1cc723b66e9e72726072a7` | 1680437 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-validation.tsv` |
| `raw_30s_cleantags_50artists.tsv` | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | 7807534 | `https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/raw_30s_cleantags_50artists.tsv` |

The existing source schema has no license/title/page fields. The separate `raw.meta.tsv` and audio license index were not acquired; no extra metadata was downloaded. No track page URL was guessed from a track ID or `PATH`.

## Track-level evidence coverage

| Measure | Count |
|---|---:|
| Design A metadata candidate tracks | 39,532 |
| Candidate distinct source artist IDs | 3,034 |
| Candidate tracks with an individual license identifier in acquired files | 0 |
| Candidate tracks with an individual license URL in acquired files | 0 |
| Candidate tracks with a verified authoritative track page | 0 |
| Individually verified eligible tracks | 0 |
| Provisionally compatible tracks identifiable from acquired license values | 0 |
| Known track-license-restricted tracks identified from acquired values | 0 |
| Missing / unverifiable track-level license records | 39,532 |
| Candidates requiring human review | 39,532 |

“Zero known restricted” means the local files contain no individual license values from which to classify a restricted track. It does **not** mean the audio is unrestricted. All candidates remain subject to the repository-level non-commercial research/academic condition, and all individual audio rights remain unresolved. No track was promoted to eligible from a dataset-level license statement.

The [official pinned license-index page](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt) identifies a large license file, but GitHub’s page reports that it cannot render the file. The index is not among the four acquired TSVs, and the task prohibits additional metadata acquisition. The official documentation says that a separate `raw.meta.tsv` contains titles and track URLs, but it is also absent locally. Thus no authoritative per-track page could be selected or tested without inventing a URL or acquiring more metadata.

## Rights-review register

The complete deterministic register is [`data/mtg_jamendo/metadata/track_license_review.csv`](../../data/mtg_jamendo/metadata/track_license_review.csv) (**39,532 candidate rows**, one per track with at least one selected genre). It includes source track and artist IDs, exact selected genre tags, official split, the metadata-license value in a separately named column, blank unknown audio license/title/URL/evidence fields, `UNKNOWN` license family, `NOT_VERIFIED` activity and verification statuses, and `human_review_required=true`.

The register intentionally does not populate `license_identifier`, `license_url`, `track_page_url`, `evidence_source`, or `evidence_date`. A blank is not permission. Its `metadata_license_value` column records CC BY-NC-SA 4.0 for the metadata only; it must not be interpreted as the audio license. Every audio activity except commercial use remains `NOT_VERIFIED`; `commercial_use_status=VERIFIED_PROHIBITED` records the repository-wide non-commercial-only term (absent separate prior written Jamendo authorization), not an individual track-license finding. No status is `APPROVED` or `VERIFIED_ELIGIBLE`.

## Genre-level candidate and rights counts

Track counts for genres overlap because the task is multi-label. Artist counts are distinct `ARTIST_ID`s within a genre.

| Genre | Candidate tracks | Candidate artists | Individual license evidence | Potentially compatible | Verified eligible tracks / artists | Known restricted IDs | Missing / unverifiable | Human review | Candidate top-10% artist share | Candidate artist HHI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Electronic | 16,480 | 1,546 | 0 | 0 | 0 / 0 | 0 | 16,480 | 16,480 | 52.95% | 0.00319 |
| Rock | 6,865 | 1,019 | 0 | 0 | 0 / 0 | 0 | 6,865 | 6,865 | 44.05% | 0.00342 |
| Pop | 7,805 | 993 | 0 | 0 | 0 / 0 | 0 | 7,805 | 7,805 | 49.62% | 0.00453 |
| Experimental | 3,941 | 598 | 0 | 0 | 0 / 0 | 0 | 3,941 | 3,941 | 57.95% | 0.02485 |
| Classical | 5,602 | 567 | 0 | 0 | 0 / 0 | 0 | 5,602 | 5,602 | 55.32% | 0.00841 |
| Jazz | 2,371 | 402 | 0 | 0 | 0 / 0 | 0 | 2,371 | 2,371 | 56.68% | 0.02033 |
| Folk | 2,498 | 347 | 0 | 0 | 0 / 0 | 0 | 2,498 | 2,498 | 53.92% | 0.01662 |
| Hip-Hop | 2,657 | 335 | 0 | 0 | 0 / 0 | 0 | 2,657 | 2,657 | 55.10% | 0.03444 |

Candidate track distributions are concentrated; top-10% artist share and HHI below are descriptive of the *unfiltered metadata candidate pool*, not an eligible audio pool. With zero verified tracks, eligible artist contribution distributions, HHI and post-rights-filtering label co-occurrence are **N/A**, not zero-valued estimates.

## Official split and per-genre audit

The official split assignments remain unchanged and artist-disjoint by source ID. The audit’s selected candidates all have exactly one official split role. Counts below distinguish the metadata candidate upper bound from individual evidence; a candidate is not an eligible recording.

| Split | Candidate tracks | Candidate artists | License evidence | Verified eligible | Missing / unverified | Known restricted IDs | Human review |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Train | 23,048 | 1,820 | 0 | 0 | 23,048 | 0 | 23,048 |
| Validation | 7,977 | 606 | 0 | 0 | 7,977 | 0 | 7,977 |
| Test | 8,507 | 608 | 0 | 0 | 8,507 | 0 | 8,507 |

| Split | Genre | Candidate tracks | Candidate artists | Verified eligible tracks | Verified eligible artists |
| --- | --- | --- | --- | --- | --- |
| Train | Electronic | 10,034 | 932 | 0 | 0 |
| Validation | Electronic | 2,921 | 303 | 0 | 0 |
| Test | Electronic | 3,525 | 311 | 0 | 0 |
| Train | Rock | 3,995 | 608 | 0 | 0 |
| Validation | Rock | 1,499 | 194 | 0 | 0 |
| Test | Rock | 1,371 | 217 | 0 | 0 |
| Train | Pop | 4,523 | 611 | 0 | 0 |
| Validation | Pop | 1,621 | 198 | 0 | 0 |
| Test | Pop | 1,661 | 184 | 0 | 0 |
| Train | Experimental | 2,099 | 341 | 0 | 0 |
| Validation | Experimental | 696 | 137 | 0 | 0 |
| Test | Experimental | 1,146 | 120 | 0 | 0 |
| Train | Classical | 3,361 | 334 | 0 | 0 |
| Validation | Classical | 1,277 | 125 | 0 | 0 |
| Test | Classical | 964 | 108 | 0 | 0 |
| Train | Jazz | 1,296 | 225 | 0 | 0 |
| Validation | Jazz | 631 | 94 | 0 | 0 |
| Test | Jazz | 444 | 83 | 0 | 0 |
| Train | Folk | 1,399 | 203 | 0 | 0 |
| Validation | Folk | 409 | 67 | 0 | 0 |
| Test | Folk | 690 | 77 | 0 | 0 |
| Train | Hip-Hop | 1,200 | 193 | 0 | 0 |
| Validation | Hip-Hop | 808 | 59 | 0 | 0 |
| Test | Hip-Hop | 649 | 83 | 0 | 0 |

### Metadata-candidate cardinality and co-occurrence

| Selected labels on candidate track | Metadata candidates (not cleared) | Verified eligible |
| --- | --- | --- |
| 0 | 0 | 0 |
| 1 | 31,700 | 0 |
| 2 | 7,046 | 0 |
| 3 | 719 | 0 |
| 4 | 65 | 0 |
| 5 | 2 | 0 |
| 6 | 0 | 0 |
| 7 | 0 | 0 |
| 8 | 0 | 0 |

| Genre pair | Candidate tracks with both | Verified eligible pair count |
| --- | --- | --- |
| Electronic / Experimental | 2,046 | N/A — no individually verified tracks |
| Rock / Pop | 1,836 | N/A — no individually verified tracks |
| Electronic / Pop | 1,301 | N/A — no individually verified tracks |
| Pop / Folk | 569 | N/A — no individually verified tracks |
| Electronic / Rock | 554 | N/A — no individually verified tracks |
| Electronic / Hip-Hop | 525 | N/A — no individually verified tracks |
| Rock / Folk | 362 | N/A — no individually verified tracks |
| Electronic / Classical | 261 | N/A — no individually verified tracks |
| Jazz / Hip-Hop | 253 | N/A — no individually verified tracks |
| Rock / Experimental | 226 | N/A — no individually verified tracks |
| Electronic / Jazz | 218 | N/A — no individually verified tracks |
| Pop / Jazz | 194 | N/A — no individually verified tracks |
| Pop / Hip-Hop | 160 | N/A — no individually verified tracks |
| Experimental / Hip-Hop | 154 | N/A — no individually verified tracks |
| Classical / Jazz | 135 | N/A — no individually verified tracks |
| Pop / Experimental | 131 | N/A — no individually verified tracks |
| Rock / Jazz | 129 | N/A — no individually verified tracks |
| Experimental / Jazz | 103 | N/A — no individually verified tracks |
| Experimental / Classical | 89 | N/A — no individually verified tracks |
| Pop / Classical | 83 | N/A — no individually verified tracks |
| Classical / Folk | 73 | N/A — no individually verified tracks |
| Electronic / Folk | 42 | N/A — no individually verified tracks |
| Rock / Classical | 42 | N/A — no individually verified tracks |
| Rock / Hip-Hop | 40 | N/A — no individually verified tracks |
| Experimental / Folk | 38 | N/A — no individually verified tracks |
| Jazz / Folk | 29 | N/A — no individually verified tracks |
| Classical / Hip-Hop | 12 | N/A — no individually verified tracks |
| Folk / Hip-Hop | 8 | N/A — no individually verified tracks |

The pairwise counts above describe the source metadata only. After strict individual rights filtering the cohort is empty, so multi-label coverage, pairwise co-occurrence and per-genre artist concentration of an eligible audio cohort cannot be calculated. No synthetic or substitute cohort was created.

## Visualizations

- [license_status_distribution.png](visualizations/stage12/license_status_distribution.png)
- [license_status_by_genre.png](visualizations/stage12/license_status_by_genre.png)
- [eligible_artist_counts_by_genre.png](visualizations/stage12/eligible_artist_counts_by_genre.png)
- [eligible_track_counts_by_genre.png](visualizations/stage12/eligible_track_counts_by_genre.png)
- [rights_filtered_split_distribution.png](visualizations/stage12/rights_filtered_split_distribution.png)
- [rights_filtered_label_cardinality.png](visualizations/stage12/rights_filtered_label_cardinality.png)

Charts explicitly label candidate counts as not cleared and plot zero verified-eligible counts. They do not present provisional records as approved.

## Limitations and unresolved review work

- No per-track titles, album titles, audio license values, license URLs, track URLs or individual evidence dates were present in the four local files.
- The official license index is referenced but not available locally; its GitHub page does not render its contents. No row-level values were extracted from it.
- No individual track license page was visited because the acquired sources contain no authoritative track-page URLs.
- Broken/unavailable individual license URLs cannot be counted: no such URLs were supplied or tested.
- Artist-level license assumptions were not made. A license associated with one work cannot be transferred to another work by the same artist.
- The repository-wide non-commercial research/academic condition applies independently; commercial use requires prior written Jamendo authorization according to the pinned README.
- Features, embeddings, trained weights, redistribution and transformations require separate human review; no blanket permission is claimed.

## Tests and reproduction

Focused tests run: `32 passed in 13.00s` across the existing Stage 1.0 / 1.1 suites and new Stage 1.2 tests. The audit runner is [`scripts/audit_mtg_track_licenses.py`](../../scripts/audit_mtg_track_licenses.py). No audio, previews, model weights or new metadata were downloaded.
