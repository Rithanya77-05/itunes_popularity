# ArtistPulse Stage 1.3 - Final Readiness Decision

**Decision date:** 2026-11-29  
**Project root:** `D:\music`  
**Pinned MTG-Jamendo commit:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`

## Final status

# NOT READY — RIGHTS EVIDENCE INSUFFICIENT

Do not acquire or process MTG-Jamendo audio. The official documentation describes per-track licenses and a Jamendo API method that can include license information, but a bounded test against one local candidate returned a suspended-application error. The dataset-to-API ID mapping was not verified, no individual track page was inspected, the audio-license index contents were not available from its GitHub page, and current API/website terms need confirmation. No candidate is cleared for audio acquisition, processing, training, or output distribution.

## Verified facts

### Existing project evidence

- Stage 1.2 audited 39,532 metadata candidates across 3,034 artists.
- The acquired four TSVs contain track ID, artist ID, album ID, path, duration, and tags, but no individual audio-license ID, license URL, or track-page URL.
- Stage 1.2 found zero individual licenses, zero verified eligible tracks, and 39,532 missing/unverifiable individual records.
- The metadata license is CC BY-NC-SA 4.0; it is not the audio license.
- The official train, validation, and test files remain the existing artist-disjoint partitions. No split changes were made in Stage 1.3.

### Official-source research

1. The MTG-Jamendo documentation says that a separate `raw.meta.tsv` contains track URLs, titles, and other additional metadata. It is not among the local acquired files.
2. The pinned repository README says audio files have individual Creative Commons licenses and points to `audio_licenses.txt`. It also says the dataset is solely for non-commercial research and academic use; other use requires prior written Jamendo authorization.
3. The pinned `audio_licenses.txt` GitHub page reports a 12.1 MB file that cannot be rendered. Its individual rows were not retrieved.
4. Jamendo's official API track documentation describes integer-ID lookup and `include=licenses`. It requires a client ID and documents track audio/download URL fields. The general read-method documentation says returned fields cannot be switched off.
5. Jamendo's linked API Terms of Use page says last modified 2013-09-17. It addresses non-commercial API use, request restrictions, caching, and application attribution/backlinks. Its current applicability needs confirmation.
6. The current Jamendo Music Terms of Use route was reachable, but the dynamic page did not expose operative terms in the retrieved public text.
7. Creative Commons legal codes describe BY, NC, SA, and ND conditions, but they do not resolve whether these specific features, embeddings, or model weights are adaptations or otherwise restricted.

### Bounded API feasibility request

Three HTTPS GET requests to the documented read endpoint queried the same `id=241` with `include=licenses`, using the public test-only read API client ID printed on Jamendo's official authentication page. The ID `241` was hypothesized from local `track_0000241`; this was not treated as an established crosswalk. The third request was a redundant diagnostic after the code-11 failure was already visible; no more requests were made.

The responses available for inspection were `status=failed`, code `11`, with the message `Jamendo Api Suspended Application Error: Your application has been suspended, please contact Jamendo`; they contained zero results. No additional track IDs were queried. A redundant same-ID request was made while diagnosing response output after the first visible failure; no requests were made after that. No audio was requested, streamed, or downloaded; no audio or media URL was returned or followed. The test produced no rights evidence.

## Rights matrix conclusion

| Area | Stage 1.3 conclusion |
|---|---|
| Metadata-only analysis | Conditionally permitted for non-commercial academic work subject to the metadata license and attribution/share-alike requirements |
| Individual audio download and local storage | Unresolved; no track is cleared and retention terms are unknown |
| Signal processing and handcrafted features | Unresolved; no blanket grant verified |
| Pretrained embeddings, model training, and evaluation | Unresolved; audio rights and the pretrained model's separate license must both be reviewed |
| Feature/embedding retention or sharing | Unresolved; do not infer permission from audio access |
| Model-weight publication/distribution | Unresolved; no blanket permission established |
| Attribution | Conditional on each track's actual license; API application terms additionally describe creator/Jamendo credit and a direct track-page backlink |
| ShareAlike and NoDerivatives | Track-specific and output-specific analysis required; no affected track has been identified |
| Commercial deployment | Restricted by the pinned dataset statement absent prior written Jamendo authorization |

These are evidence findings, not legal advice. See [stage13_rights_and_ml_use_matrix.md](stage13_rights_and_ml_use_matrix.md) for all activity-by-activity classifications, explanations, and source URLs.

## Track lookup and rights-holder questions

An official API mechanism is documented, but it is not currently usable for this audit: the only documented test credential returned code 11, and no dataset-ID crosswalk was verified. The API terms page is old, and the current website terms were not readable through the reviewed public page. The track-page license-display statement does not establish public unauthenticated access or a URL pattern.

Written clarification is required before any proposed pilot under the current evidence. At minimum, obtain:

1. An official mapping from each selected MTG-Jamendo track ID to its Jamendo track page and current license evidence.
2. Confirmation of current API access terms, permitted lookup/caching, and whether API track IDs map to the dataset IDs.
3. Written answers for audio acquisition, storage/deletion, signal processing, feature extraction, embedding extraction, training/evaluation, derived-data retention/sharing, and model-weight publication.
4. Track-level review of attribution and any NC, SA, ND, Jamendo Pro, or custom terms.
5. Confirmation of whether academic reports, public repositories, portfolios, and presentations remain within the non-commercial academic condition.
6. Separate prior written authorization before any commercial or monetized use, as required by the pinned repository statement.

The permission request is prepared but **has not been sent**: [stage13_permission_request_draft.md](stage13_permission_request_draft.md).

## Recommended fallback strategy

**Recommend option C: a two-dataset strategy.**

- Continue metadata-only analysis of MTG-Jamendo within the documented non-commercial academic and metadata-license conditions. Keep the 1.2 register and official splits unchanged.
- In parallel, evaluate a separate candidate audio dataset using the criteria below. Do not declare a dataset cleared until its primary-source license and intended ML uses are verified.
- Revisit MTG-Jamendo audio only after written clarification, a verified track-level mapping, and track-by-track eligibility review.

This preserves completed MTG-Jamendo metadata work while preventing unresolved audio rights from blocking all audio-pipeline research. It avoids prematurely replacing the multi-label benchmark or treating a dataset-level statement as track-specific permission.

### Alternative-dataset selection criteria

- Primary-source audio license or written permission explicitly covers academic research and, where needed, machine-learning training.
- Audio access, local storage, retention, processing, and deletion terms are documented.
- Track/artist identities and attribution information are available from an official source.
- Sufficient multi-genre track and artist support exists for the intended task.
- Official artist-disjoint split membership is provided, or a documented artist-disjoint design can be built without identity leakage.
- Derived feature/embedding retention, sharing, and model distribution are explicitly addressed or separately cleared.
- Commercial restrictions, attribution, ShareAlike, NoDerivatives, and third-party rights are understandable.
- Dataset terms permit the proposed public academic report, repository, portfolio, and presentation, or those uses can be separately authorized.

No alternative dataset is declared legally cleared in this report. Stage 1.0 FMA artifacts and benchmarks are not modified or newly assessed here.

## Integrity and execution boundaries

After creating this report set, the four acquired TSVs still match their manifest SHA-256 values. The acquisition manifest, Stage 1.2 register, and all three Stage 1.2 reports match the SHA-256 baselines recorded before Stage 1.3. The pinned commit remains unchanged. No audio acquisition, stream, preview, feature extraction, embedding generation, model operation, package installation, direct email/contact with Jamendo/MTG/artists/rightsholders, or split modification was performed. Three documented read-only metadata API GETs were made for one candidate ID; the responses available for inspection failed without returning results or media URLs.

Stage 1.3 adds documentation only. The existing Stage 1.0, 1.1, and 1.2 focused suites passed: **32 passed in 16.29s** using `D:\music\.venv\Scripts\python.exe -m pytest -q D:\music\tests\test_mtg_metadata.py D:\music\tests\test_mtg_metadata_eda.py D:\music\tests\test_mtg_license_audit.py`. These tests do not prove legal permission.

## Required reports

1. [Official track-license mechanism](stage13_official_track_license_mechanism.md)
2. [Rights and ML use matrix](stage13_rights_and_ml_use_matrix.md)
3. [Unsent permission request draft](stage13_permission_request_draft.md)
4. [Final readiness decision](stage13_final_readiness_decision.md)

## Primary sources accessed 2026-11-29

- MTG-Jamendo dataset documentation: https://mtg.github.io/mtg-jamendo-dataset/
- Pinned MTG-Jamendo README: https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md
- Pinned audio-license index page: https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt
- Jamendo API track documentation: https://developer.jamendo.com/v3.0/tracks
- Jamendo API read methods: https://developer.jamendo.com/v3.0/read-methods
- Jamendo API authentication: https://developer.jamendo.com/v3.0/authentication
- Jamendo API Terms of Use: https://devportal.jamendo.com/api_terms_of_use
- Jamendo Music Terms of Use: https://www.jamendo.com/legal/terms-of-use
- Creative Commons license codes: https://creativecommons.org/licenses/
- CC AI licensing guidance: https://creativecommons.org/cc-license-guidance/
