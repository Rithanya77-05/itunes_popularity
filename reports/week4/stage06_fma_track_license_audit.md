# ArtistPulse Stage 0.6 — FMA Track-Level License Audit

**Review date:** 2026-11-29  
**Scope:** Read local official FMA Small metadata for the complete initial 3,000-track selection and the Stage 0 fresh unseen-artist candidate set. This is a metadata audit, **not legal clearance**. No audio was downloaded or reprocessed.

## Evidence source and per-track coverage

The source is `data/raw/fma/fma_metadata/fma_metadata/tracks.csv`, obtained from the FMA metadata archive URL `https://os.unil.cloud.switch.ch/fma/fma_metadata.zip`. `data/manifests/metadata_download_manifest.json` records that archive's SHA-1 as `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`. The audit reads `track__license`, `artist__id`, `track__genre_top`, and `set__subset`; the official metadata field contains human-readable license labels, not per-track license URLs. The related `track__information` field is free-form HTML/description and is not reliable license evidence.

Thus every inventory row records the metadata archive URL and SHA-1 as **provenance**, while `track_specific_license_evidence_url` is blank for all 7,343 unique track rows. No individual FMA rights page was fetched or independently verified. Do not treat the archive URL or a Creative Commons-looking label as proof of the track's current grant.

The machine-readable proposal is [stage06_fma_license_review_proposal.csv](./stage06_fma_license_review_proposal.csv). It is an audit/review queue, not a train/validation/evaluation manifest and not an eligibility decision. It includes track/artist/genre, exact raw license text, restriction flags, source scopes, audio/extraction status, archive provenance, empty per-track evidence URL, and blank human-review fields.

## Original selected benchmark

The initial selection is reconstructed as the current 2,997-row `data/manifests/fma_selected_3000.csv` plus the three excluded IDs in `data/manifests/fma_selection_summary.json`: `99134`, `108925`, `133297`. This gives 3,000 tracks, exactly 375 per genre, from 1,828 artists when those excluded tracks' artists are included.

| Genre | Tracks | NC label | ND label | ShareAlike label | Attribution label | CC0 label | Public Domain label |
|---|---:|---:|---:|---:|---:|---:|---:|
| Electronic | 375 | 315 | 80 | 224 | 374 | 0 | 0 |
| Experimental | 375 | 331 | 117 | 195 | 373 | 1 | 1 |
| Folk | 375 | 362 | 220 | 126 | 375 | 0 | 0 |
| Hip-Hop | 375 | 308 | 145 | 166 | 373 | 0 | 0 |
| Instrumental | 375 | 321 | 122 | 117 | 374 | 0 | 1 |
| International | 375 | 359 | 234 | 113 | 368 | 0 | 2 |
| Pop | 375 | 369 | 143 | 164 | 375 | 0 | 0 |
| Rock | 375 | 333 | 187 | 148 | 371 | 0 | 0 |
| **Total** | **3,000** | **2,698** | **1,248** | **1,253** | **2,983** | **1** | **4** |

Flags overlap; counts are not additive. All 3,000 have a non-empty license field, but 12 use legacy/custom labels that need exact-term review (including Sampling Plus/Music Sharing forms). None has been individually checked against a rights page. Three source tracks were excluded as invalid audio; among the remaining 2,997, the existing extraction manifest records 2,996 feature successes and one failure (`107535`, silent waveform). Source-audio validity and feature-extraction success are separate statuses.

## Fresh candidate pool and license flags

Stage 0's preliminary metadata candidate rule excluded the 1,826 artists in the surviving official splits. Its 4,345 rows included two invalid selected tracks (`108925`, `133297`) whose artists were not represented in those surviving splits. Applying the stronger rule that excludes artists from the **entire initial 3,000 selection** (1,828 artists) and excludes the known invalid IDs gives 4,343 candidate rows and 481 artists. Counts below are before license screening; per-genre artist counts overlap when an artist has tracks in multiple genres.

| Genre | Corrected candidate tracks | Artists in genre | NC | ND | ShareAlike | Attribution | CC0 | Public Domain label | PD Mark label | Missing license | Art Libre |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Electronic | 562 | 73 | 376 | 99 | 245 | 562 | 0 | 0 | 0 | 0 | 0 |
| Experimental | 510 | 101 | 359 | 114 | 255 | 476 | 1 | 29 | 4 | 0 | 0 |
| Folk | 540 | 52 | 463 | 192 | 244 | 535 | 0 | 0 | 0 | 5 | 0 |
| Hip-Hop | 571 | 33 | 359 | 160 | 190 | 571 | 0 | 0 | 0 | 0 | 0 |
| Instrumental | 499 | 14 | 402 | 57 | 93 | 452 | 47 | 0 | 0 | 0 | 0 |
| International | 566 | 51 | 495 | 363 | 152 | 560 | 0 | 0 | 0 | 0 | 6 |
| Pop | 548 | 56 | 487 | 173 | 285 | 528 | 0 | 7 | 13 | 0 | 0 |
| Rock | 547 | 109 | 443 | 180 | 268 | 542 | 5 | 0 | 0 | 0 | 0 |
| **Total** | **4,343** | **481 distinct artists overall** | **3,384** | **1,338** | **1,732** | **4,226** | **53** | **36** | **17** | **5** | **6** |

These are overlapping label flags. “Public Domain Mark” is kept separate from a Public Domain dedication; it is not treated as a license grant by itself. A further six Art Libre records require identifying the exact terms. Candidate per-genre artist counts sum to more than 481 because of multi-genre artists.

## Review categories and disposition

- **Individually verified and potentially suitable:** **0 tracks confirmed.** The metadata archive is checksum-identified, but no row has a verified track-specific rights page/reviewer decision.
- **Metadata present, human review required:** 2,983 original rows with Attribution wording and all 4,332 familiar Attribution/CC/PD-style candidate rows. BY attribution conditions must be tracked; NC requires the project-use category to be confirmed; SA requires review of any shared derivatives or datasets.
- **Missing or ambiguous:** original has 12 legacy/custom license labels and no blank license fields; fresh candidates have five blank labels and six Art Libre labels requiring exact-term lookup. The 17 Public Domain Mark labels also need source verification.
- **Potential conflict flags:** original: 2,698 NC, 1,248 ND, 1,253 SA; candidates: 3,384 NC, 1,338 ND, 1,732 SA. NC may conflict with commercial use; ND raises questions for adaptations and redistribution; SA can impose conditions on shared adaptations. The legal effect on internal feature extraction, embeddings, model weights, or reports is not determined here.
- **PD/CC0-looking candidates:** 89 corrected candidates have a CC0 or “Public Domain” label (53 + 36), across only five artists and four genres. These remain unverified. Do not include the separate 17 Public Domain Mark records in this count.

The FMA fields do not contain a per-track evidence URL. The inventory leaves that field blank rather than constructing an unverified URL from the track ID or inferring a license deed URL from text. Human review must resolve the exact track page, rights holder, applicable license version, use, attribution, and any redistribution conditions.

## Retaining the historical benchmark

The existing model, feature records, reports, and scores can remain preserved as an internal historical record pending institutional/legal advice; this is not a conclusion that prior use or retention is legally permitted. Do not distribute original audio or derived features/models, and do not perform further processing of unresolved tracks, until the relevant rights have been reviewed. Do not rewrite or delete the original benchmark artifacts.

Sources: local `data/manifests/metadata_download_manifest.json`, `fma_selection_summary.json`, `fma_selected_3000.csv`, `fma_audio_integrity.csv`, `data/processed/fma_features.csv`, and `data/processed/fma_feature_extraction_manifest.json`; [FMA repository](https://github.com/mdeff/fma) and [FMA paper](https://arxiv.org/abs/1612.01840). The inventory contains the row-level license text and the same archive provenance for each record.
