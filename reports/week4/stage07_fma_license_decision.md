# ArtistPulse Stage 0.7 — FMA License Decision

**Review date:** 2026-11-29. This is a research review, not a legal determination. No audio was downloaded or reprocessed, and no existing dataset or manifest was changed.

## Local metadata evidence

The local source is [`tracks.csv`](../../data/raw/fma/fma_metadata/fma_metadata/tracks.csv), within the FMA metadata archive whose URL and SHA-1 are recorded in [`metadata_download_manifest.json`](../../data/manifests/metadata_download_manifest.json): `https://os.unil.cloud.switch.ch/fma/fma_metadata.zip`, SHA-1 `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`.

| Field | Use / limitation |
|---|---|
| `track_id` (index) | Track identifier. |
| `artist__id`, `artist__name`, `artist__website` | Artist identification; website is not itself a track-level license grant. |
| `track__title`, `track__genre_top`, `set__subset` | Descriptive metadata and FMA subset. |
| `track__license` | Human-readable license label only; no dedicated license URI/version field. |
| `track__information` | Free-form description/HTML, not a reliable rights record. |

There is no dedicated track URL or rights-evidence URL in these fields. A prior audit's row-level inventory, [`stage06_fma_license_review_proposal.csv`](stage06_fma_license_review_proposal.csv), leaves per-track evidence URLs blank. The metadata archive URL proves metadata provenance, not the current rights grant for a recording. The older FMA API notebook describes ID lookup requiring an API key; no API request was made. Do not construct track pages from IDs or treat descriptions as authoritative rights pages.

FMA documentation distinguishes its metadata license from audio: metadata is offered under CC BY 4.0, while audio licenses are chosen by artists. See the [FMA repository](https://github.com/mdeff/fma) and [FMA paper](https://arxiv.org/abs/1612.01840). Creative Commons sources: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). These links explain license families; they do not prove any track's specific license.

## Review statuses

Statuses are evidence states, not clearance. A separate human-review flag may apply alongside a status.

| Status | Rule used |
|---|---|
| `VERIFIED_POTENTIALLY_SUITABLE` | Track-specific authoritative source, exact applicable grant/version and rights holder verified; human review concludes the stated research scope is potentially compatible. Not assigned in this audit. |
| `VERIFIED_RESTRICTED` | Track-specific authoritative evidence verified and a restriction/conflict relevant to the stated scope identified. Not assigned in this audit because no track-level rights page was verified. |
| `REQUIRES_HUMAN_REVIEW` | Review action/flag for non-empty but ambiguous or unresolved metadata, conflicting sources, attribution obligations, or terms needing interpretation. |
| `MISSING_LICENSE` | Empty license field. |
| `SOURCE_UNVERIFIED` | A non-empty label exists, but no authoritative track-level evidence has been verified. |

## Counts and restrictions

| Cohort | Tracks | `SOURCE_UNVERIFIED` | `MISSING_LICENSE` | Track-level verified statuses | Human review queue |
|---|---:|---:|---:|---:|---:|
| Original initial selection (2,997 retained + 3 known invalid) | 3,000 | 3,000 | 0 | 0 | 3,000 |
| Fresh unseen-artist metadata candidates | 4,343 | 4,338 | 5 | 0 | 4,343 |

Original raw-label flags (overlapping): 2,698 NC, 1,248 ND, 1,253 SA, 2,983 Attribution, 1 CC0 and 4 “Public Domain.” There are 12 legacy/custom labels requiring exact-term review.

Fresh candidate raw-label flags (overlapping): 3,384 NC, 1,338 ND, 1,732 SA, 4,226 Attribution, 53 CC0, 36 “Public Domain,” 17 Public Domain Mark, 6 Art Libre and 5 missing labels. Counts of flags are not additive. The 17 Public Domain Mark labels are not treated as a license or dedication; the six Art Libre entries need exact terms. A plain “Public Domain” field is an assertion to verify, not proof.

NC terms flag a non-commercial restriction; ND terms restrict sharing adaptations; SA terms can impose share-alike conditions on shared adaptations; BY terms require attribution. Their application to internal feature/embedding extraction, derived artifacts and portfolio distribution requires human/legal review. A non-commercial project assumption does not resolve source evidence or derivative-work questions.

## Evidence-backed conclusions

- **Verified potentially suitable: zero** in both cohorts.
- **Verified restricted: zero** as an evidence status, not because no restrictions appear. No rights page was individually verified.
- All non-empty raw labels remain `SOURCE_UNVERIFIED`; the affected tracks require human review. Blank fields are `MISSING_LICENSE`.
- Do not automatically promote records to either verified status by parsing a string. The existing CSV is only a review inventory and must not be changed into a benchmark manifest in this stage.

## Historical benchmark preservation

Preserve Week 1–3 artifacts and report their historical context with explicit disclosure that track-level rights remain unresolved. This audit makes no legal determination that prior use, continued storage, further processing, or distribution is permitted. Do not redistribute raw FMA audio; obtain appropriate institutional/legal advice before further processing or sharing derived artifacts.

## Assumptions

- Assumption: metadata labels are preserved as raw evidence only; they do not prove a grant, rights-holder authority, or permission for the intended use.

## Unresolved questions

- Exact current rights page, license version, rights holder and any later revocation/alternate terms for each track.
- Applicability of NC/ND/SA restrictions to internal feature/embedding generation and distribution.

## Recommendation

Leave every non-empty row `SOURCE_UNVERIFIED` until the track-level source is checked by a reviewer; retain blanks as `MISSING_LICENSE`. Do not treat the original benchmark as cleared for continued processing or distribution.

## Required future row-level evidence fields

For each track, a future review record should include: `track_id`, `artist_id`, `raw_license_text`, `license_family`, `license_version`, `source_url`, `source_capture_date`, `rights_holder_identity`, `source_verification_method`, `attribution_text`, `commercial_use_flag`, `adaptation_flag`, `share_alike_flag`, `research_scope_review`, `reviewer`, `review_date`, `review_status`, `rationale`, and `audio_extraction_status`. Unknown values must remain unknown; do not infer URL, rights-holder, or permission.

## Sources and local evidence

FMA sources above; local [`tracks.csv`](../../data/raw/fma/fma_metadata/fma_metadata/tracks.csv), [`metadata_download_manifest.json`](../../data/manifests/metadata_download_manifest.json), [`fma_selected_3000.csv`](../../data/manifests/fma_selected_3000.csv), [`fma_selection_summary.json`](../../data/manifests/fma_selection_summary.json), and Stage 0.6 [`stage06_fma_track_license_audit.md`](stage06_fma_track_license_audit.md). The machine-readable inventory remains unchanged.
