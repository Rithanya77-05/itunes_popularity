# Stage 1.2 — Acquisition Eligibility Decision

**Decision date:** 2026-11-29  
**Scope:** Rights research and metadata audit only. **No audio acquisition, preview retrieval, audio processing, feature extraction, embedding generation, training or evaluation occurred.**

## Executive decision

**No candidate is currently verified eligible for audio acquisition.** The Stage 1.0 local metadata contains no track-level license IDs, license URLs, track-page URLs or title/URL mapping. The pinned README says audio has individual Creative Commons licenses, and the official repository links an audio-license index, but its GitHub page reports that the 12.1 MB file cannot be rendered. The current task explicitly limits use to already acquired metadata; therefore no additional license metadata was fetched and no license URL was guessed.

The official metadata candidate pool has **39,532 Design A tracks / 3,034 artists**. Under strict evidence rules, the individually verified eligible cohort is **0 tracks / 0 artists**. This does not imply the recordings themselves lack compatible licenses; it means no individual record can be verified from allowed inputs. The 39,532 are candidates only, not approved audio.

## Candidate scenarios

| Scenario | Tracks | Artists | Verified eligible tracks | Eligible artists | Genre / multi-label result | Train / validation / test candidates | Unverified candidates |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A — Strict individual verification | 0 | 0 | 0 | 0 | N/A — empty verified cohort | 0 | 0 |
| B — Metadata-level preliminary compatibility | 0 identifiable from acquired license fields | 0 | 0 | 0 | N/A — no compatible IDs observed | 0 | 0 |
| C — Full Design A metadata candidate pool | 39,532 | 3,034 | 0 | 0 | Candidate cardinality: 1 labels=31,700, 2 labels=7,046, 3 labels=719, 4 labels=65, 5 labels=2, 6 labels=0, 7 labels=0, 8 labels=0 | 23,048 / 7,977 / 8,507 | 39,532 |

Scenario B is zero because none of the acquired four TSVs records an individual audio license identifier. It is **not** a claim that the official catalog has no potentially compatible licenses. Scenario C is an upper-bound metadata pool only. Scenario A is the only scenario that could support an eventual acquisition proposal, and it currently contains no verified records.

## Rights-filtered split feasibility

| Official split (unchanged) | Metadata candidate tracks | Candidate artists | Verified eligible tracks | Provisional compatible IDs | Missing / unverified | Per-genre verified eligible tracks / artists |
|---|---:|---:|---:|---:|---:|---|
| Train | 23,048 | 1,820 | 0 | 0 | 23,048 | 0 / 0 for each of 8 genres |
| Validation | 7,977 | 606 | 0 | 0 | 7,977 | 0 / 0 for each of 8 genres |
| Test | 8,507 | 608 | 0 | 0 | 8,507 | 0 / 0 for each of 8 genres |

The existing split files remain unchanged and their source artist IDs remain disjoint. Because the strict eligible cohort is empty, no post-rights-filtering genre support, artist concentration, label cardinality or pairwise overlap can establish the feasibility of an audio experiment. **Design A is metadata-feasible but not yet demonstrated rights-feasible.** It cannot proceed to acquisition on the current evidence.

## Use-case decision summary

| Activity | Status | Reason / condition |
| --- | --- | --- |
| Local download and storage | CONDITIONAL | No acquisition permitted by this stage; future use requires per-track authoritative license evidence and compliance with non-commercial dataset terms. |
| Decode / signal processing / handcrafted features | UNCLEAR | No individual track rights verified; exact application to transformations and retained outputs needs review. |
| Embedding extraction / ML training | UNCLEAR | No blanket grant; CC AI guidance explains licenses may not govern all AI uses. Does not resolve this project’s rights. |
| Validation / testing | CONDITIONAL | Same rights requirements as access and processing; zero verified eligible rows currently. |
| Feature / embedding distribution | UNCLEAR | ShareAlike, NoDerivatives and source rights may matter; legal review required. |
| Model distribution | UNCLEAR | No verified permission for trained weights; do not infer from access/training. |
| Commercial use | VERIFIED_PROHIBITED | Dataset README requires prior written Jamendo authorization for other-than-non-commercial research/academic use. |

These are evidence classifications for the planned use, not legal advice. `VERIFIED_PROHIBITED` for commercial use reflects the pinned dataset-level restriction unless prior written Jamendo authorization is obtained; it does not classify an individual license value that was not acquired.

## Conservative compatibility framework

- CC0, CC BY, and CC BY-SA identifiers may enter a preliminary-compatible review queue only after the identifier and authoritative recording source are verified. BY requires attribution; SA can constrain sharing adaptations.
- CC BY-NC and CC BY-NC-SA require non-commercial-only use; they cannot support commercial use absent separate authorization. BY-NC-SA can also impose ShareAlike when sharing adaptations.
- CC BY-ND and CC BY-NC-ND require human review of any adaptation, transformed feature, embedding, or distributed material. Do not equate ND with a blanket ban on private analysis or with unrestricted derived-data rights.
- Missing, invalid, unknown, conflicting, broken or unavailable evidence remains `UNKNOWN` / `NOT_VERIFIED` and is excluded from acquisition counts.
- No license family by itself clears audio decoding, ML training, feature retention, public distribution, model distribution or commercial use under the dataset-level restriction.

## Register and visualizations

The deterministic register is [`data/mtg_jamendo/metadata/track_license_review.csv`](../../data/mtg_jamendo/metadata/track_license_review.csv). It has 39,532 rows and conservatively marks every candidate `NOT_VERIFIED`, with `human_review_required=true`. The dataset metadata license is kept in its own column and is expressly not treated as audio permission.

- [License evidence distribution](visualizations/stage12/license_status_distribution.png)
- [License evidence by genre](visualizations/stage12/license_status_by_genre.png)
- [Eligible artist counts](visualizations/stage12/eligible_artist_counts_by_genre.png)
- [Eligible track counts](visualizations/stage12/eligible_track_counts_by_genre.png)
- [Split distribution](visualizations/stage12/rights_filtered_split_distribution.png)
- [Label cardinality](visualizations/stage12/rights_filtered_label_cardinality.png)

Candidate bars are explicitly labeled “not cleared”; verified eligible values are zero.

## Required human review and corrections

1. Obtain the official individual license mapping and the authoritative Jamendo track URL/title metadata through a separately approved metadata-access step, or resolve each track through another documented official method. The current local files do not contain this information.
2. For each intended track, check that the authoritative track page and license URL resolve, record the exact license version and evidence date, verify attribution/other restrictions, and retain an evidence trail. Never transfer one artist’s or track’s license to another recording.
3. Have a qualified human rights reviewer determine whether the planned local download, decoding, transformations, feature/embedding extraction, retention and training are within the individual license and dataset terms. Review SA/ND implications for any shared output.
4. Recalculate artist-disjoint split support only after item-level decisions. Preserve official assignments; if filtering leaves a label too sparse, stop and propose a new plan rather than moving tracks.
5. Seek written Jamendo authorization before any commercial/monetized use, consistent with the pinned README.

No broken license URLs were found because none were present to test. No titles, album names, track pages, or license identifiers were invented. No audio was acquired, and this report does not authorize acquisition.

## Test and reproducibility result

Focused test suites: **32 passed in 13.00s**. Inputs were reverified against the pinned Stage 1.0 manifest. Deterministic CSV generation and zero-promotion behavior are covered by the Stage 1.2 tests.

## Official sources

- [Official MTG-Jamendo documentation](https://mtg.github.io/mtg-jamendo-dataset/)
- [Pinned MTG-Jamendo README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md)
- [Pinned official audio license index page](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt)
- [CC license directory](https://creativecommons.org/licenses/)
- [CC license overview](https://creativecommons.org/share-your-work/cclicenses/)
- [CC AI guidance](https://creativecommons.org/cc-license-guidance/)
- [CC BY-NC-SA 4.0 legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)
- [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode)
- [CC BY-SA 4.0 legal code](https://creativecommons.org/licenses/by-sa/4.0/legalcode)
- [CC BY-NC 4.0 legal code](https://creativecommons.org/licenses/by-nc/4.0/legalcode)
- [CC BY-ND 4.0 legal code](https://creativecommons.org/licenses/by-nd/4.0/legalcode)
- [CC BY-NC-ND 4.0 legal code](https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode)

## Verdict

# READY FOR HUMAN RIGHTS REVIEW

The metadata candidate register is complete for the currently acquired Design A pool, but the verified eligible audio cohort remains empty. Human review and authoritative per-track evidence are mandatory before any acquisition. **This verdict does not authorize downloading.**
