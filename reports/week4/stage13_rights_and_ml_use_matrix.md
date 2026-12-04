# ArtistPulse Stage 1.3 - Rights and ML Use Matrix

**Review date:** 2026-11-29  
**Pinned MTG-Jamendo commit:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`  
**Scope:** Rights analysis and public-source review only. This is not legal advice and does not authorize audio acquisition.

## Executive interpretation

The acquired metadata is licensed separately from the audio. The pinned README identifies individual Creative Commons licenses for audio and limits MTG-Jamendo dataset use to non-commercial research and academic use; other use requires prior written Jamendo authorization. No individual audio license or track URL was verified for the 39,532 metadata candidates.

Accordingly, metadata analysis can continue within the stated terms, but **no audio-stage activity is cleared**. A license shown for an individual recording, an API response, an audio-download flag, or a pretrained model's license would not by itself answer every question about local retention, transformations, embeddings, model training, public model distribution, or commercial use.

## Status meanings

- **VERIFIED PERMITTED:** primary-source terms clearly support the activity for the stated scope without unresolved material conditions.
- **VERIFIED RESTRICTED:** primary-source terms clearly prohibit or constrain the activity unless stated authorization is obtained.
- **CONDITIONALLY PERMITTED:** primary sources support a path only when stated conditions and other rights are satisfied.
- **UNRESOLVED:** available evidence does not establish permission or prohibition for the exact activity.

Statuses are evidence classifications, not legal conclusions.

## Rights-and-use matrix

| Activity | Status | Evidence and applicable terms | Explanation | Written permission / review |
|---|---|---|---|---|
| Metadata analysis | CONDITIONALLY PERMITTED | Pinned README: https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md; metadata CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode | The manifest identifies the acquired files as metadata and records the metadata license separately from audio. Non-commercial academic analysis is consistent with the README, subject to attribution and NC/SA terms if metadata is shared/adapted. | No separate permission identified for private, non-commercial analysis of the acquired metadata; obtain review before commercial use or sharing adapted metadata. |
| Audio downloading | UNRESOLVED | Pinned README says audio has individual licenses and links `audio_licenses.txt`; Jamendo API track docs: https://developer.jamendo.com/v3.0/tracks | Dataset download instructions and an API's `audiodownload_allowed` field describe technical availability or a user-facing download flag, not blanket permission for this project. No candidate's license is verified. | Do not download. Obtain authoritative track-level license evidence and written clarification for the intended research workflow before a pilot. |
| Local audio storage | UNRESOLVED | Individual audio license terms are unavailable; API Terms of Use: https://devportal.jamendo.com/api_terms_of_use (last modified 2013-09-17) | No retention period, local-storage scope, or deletion rule for an ArtistPulse research copy is established by the available source files. API caching rules concern API content/apps and are not a substitute for audio storage permission. | Rights-holder/legal review; request duration, access-control, backup, and deletion conditions in writing. |
| Signal processing | UNRESOLVED | Individual track licenses absent; CC 4.0 legal-code directory: https://creativecommons.org/licenses/ | Decoding, resampling, segmentation, and normalization are separate acts from download. Whether a transformation is licensed, is an adaptation under applicable law, or is covered by an exception cannot be determined for unverified tracks. | Obtain per-track rights review and written clarification for planned transformations. |
| Handcrafted features | UNRESOLVED | Pinned README; CC license scope limitations in https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode | No source grants blanket rights to calculate and retain MFCC, chroma, spectral, rhythm, or other features for every candidate. A numeric representation's legal status is not decided by its file format. | Written clarification is required before extracting features from any candidate under the current evidence. |
| Embedding extraction | UNRESOLVED | CC AI guidance: https://creativecommons.org/cc-license-guidance/; audio licenses remain unknown | CC says its licenses communicate copyright permissions where copyright applies and that many AI uses may fall outside copyright's scope. That does not establish this project's permission, nor resolve other rights or dataset terms. | Review both the individual audio rights and the separate encoder/model license; seek written clarification before processing. |
| Model training | UNRESOLVED | Pinned README; CC AI guidance above | The dataset's research-purpose statement does not expressly settle the exact use of each recording, representation, or model-training process. Training on features/embeddings is distinct from permission to download audio or distribute resulting weights. | Seek written clarification for training; review the rights and license of each pretrained model separately. |
| Model evaluation | UNRESOLVED | Same dataset-level and individual-track evidence | Evaluation still requires a lawful basis to access and process the selected recordings and labels; no rights-filtered cohort exists. | No evaluation on MTG-Jamendo audio until the acquisition and processing gate is passed. |
| Feature retention | UNRESOLVED | CC license family terms; no track-level license values | No blanket permission to retain derived vectors after audio deletion is documented. Retention and disclosure can differ from private computation. | Ask specifically about storage duration, backups, audit artifacts, and publication. |
| Embedding retention | UNRESOLVED | CC AI guidance; no individual licenses; encoder license must be separately reviewed | The status of embeddings is not automatically equivalent to either source audio or model weights. | Ask for explicit written retention and disclosure conditions. |
| Feature/embedding sharing | UNRESOLVED | Individual CC terms and API attribution conditions may apply; no output-specific grant found | Public distribution may raise source-rights, NC, attribution, SA, ND, database, or terms-of-service questions. Do not infer that vectors are free to publish because they are numerical. | Written rights-holder/legal review required before sharing any derived representation. |
| Model distribution | UNRESOLVED | Pinned README; CC AI guidance | No official blanket statement addresses distribution of model parameters trained on these recordings. The training dataset license, rights in input works, model architecture license, and output questions are distinct. | Seek written clarification before publishing or distributing weights. |
| Commercial deployment | VERIFIED RESTRICTED | Pinned README states non-commercial research/academic use only and requires prior written Jamendo authorization for other use; API Terms of Use clause 3.3 also directs commercial use to Jamendo | Commercial use is outside the stated dataset permission absent separate authorization. A particular track's more permissive CC license does not override the dataset-level restriction. | Prior written Jamendo authorization is required under the pinned dataset statement. Rights-holder/legal review remains necessary. |
| Attribution | CONDITIONALLY PERMITTED | Relevant CC legal codes; API Terms of Use clause 4.1 | BY-family terms require attribution, license link and change indication when applicable. The API Terms additionally require creator/Jamendo credit and a direct content-page backlink for an API application. Track-level attribution names and URLs are unavailable. | Record exact creator, title, source URL, license/version, and changes for each cleared track; confirm whether API-app branding/backlink terms apply to a research report or repository. |
| Share-alike | UNRESOLVED | CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/legalcode; metadata CC BY-NC-SA 4.0 | SA applies to sharing Adapted Material as defined by the applicable license. Whether a particular feature, embedding, dataset, or model is Adapted Material is not resolved here. Metadata SA is not an audio license. | Review each track's actual license and planned output with a qualified reviewer before sharing. |
| No-derivatives | UNRESOLVED | CC BY-ND 4.0: https://creativecommons.org/licenses/by-nd/4.0/legalcode; CC BY-NC-ND 4.0: https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode | ND limits sharing adapted material under the license; it must not be treated as either a blanket ban on private analysis or automatic permission to distribute derived outputs. No individual ND track is known. | Determine the exact license and intended output with rights-holder/legal review before processing or distribution. |

## License-family implications

The official pinned README states that audio uses **individual Creative Commons licenses**, but the content of its 12.1 MB `audio_licenses.txt` index was not retrieved. The exact license families, versions, and track-by-track allocation in this dataset therefore remain unverified. The following is a screening explanation of relevant license elements, not a claim that a particular family is present on a particular candidate.

| Family / element | General issue to review | ArtistPulse consequence |
|---|---|---|
| CC0 | A rights holder may waive copyright and related rights to the extent possible; CC0 does not prove that the uploader held all relevant rights or remove separate dataset terms. | Potentially less restrictive, but still verify the recording source and MTG-Jamendo terms. Presence in the audio index is unconfirmed. |
| CC BY | Attribution, license link, and indication of changes are required when exercising licensed rights. | Preserve source/title/creator/license evidence and comply with any dataset attribution. |
| CC BY-SA | BY conditions plus ShareAlike when sharing Adapted Material. | Whether features, embeddings, or weights are adaptations is unresolved; do not assign a license to derived outputs without review. |
| CC BY-NC | Non-commercial limitation applies to licensed rights. | A student research context may be non-commercial, but portfolio, advertising, monetization, or future deployment needs separate assessment. |
| CC BY-NC-SA | NC plus ShareAlike obligations for shared adaptations. | The pinned dataset's non-commercial condition applies independently; output licensing questions remain unresolved. |
| CC BY-ND | Sharing Adapted Material is restricted; private processing and the status of model-derived artifacts require context-specific analysis. | Do not process or distribute a track under ND without exact track evidence and human review. |
| CC BY-NC-ND | NC and ND conditions both matter. | Highest caution for transformation and distribution; no track-specific status is known. |
| Jamendo Pro / custom terms | API track docs state `include=licenses` can expose Creative Commons and Jamendo Pro license information. | A Pro or custom grant is not interchangeable with CC; read the actual terms and ensure the research use is covered. No such license was verified. |

The CC 4.0 legal codes reviewed are not evidence that every dataset audio license is version 4.0. The API documentation itself mentions Creative Commons and Jamendo Pro license information; the actual audio index and individual records were not inspected.

### Creative Commons source evidence

These official Creative Commons sources were reviewed on **2026-11-29**. The license-code pages identify the stated version but do not show a publication or page-update date; consult their linked errata for later corrections. These legal codes explain license terms, not which tracks carry them.

| Exact source title / publisher | Official URL | Version / relevant section | What it establishes / limitation |
|---|---|---|---|
| Licenses List / Creative Commons | https://creativecommons.org/licenses/ | 4.0 International list; page reviewed 2026-11-29 | Lists the six CC 4.0 license combinations; it does not identify MTG-Jamendo track assignments. |
| CC0 1.0 Universal / Creative Commons | https://creativecommons.org/publicdomain/zero/1.0/legalcode | Version 1.0; Statement of Purpose | Explains CC0's rights-waiver/public-domain dedication approach; it does not confirm that any MTG-Jamendo audio is CC0 or address dataset-specific conditions. |
| Attribution 4.0 International / Creative Commons | https://creativecommons.org/licenses/by/4.0/legalcode | Version 4.0; Sections 2-3 | Establishes licensed reuse subject to license conditions, including attribution; does not determine whether an ML output is an adaptation. |
| Attribution-ShareAlike 4.0 International / Creative Commons | https://creativecommons.org/licenses/by-sa/4.0/legalcode | Version 4.0; Sections 2-3 | Establishes attribution and ShareAlike conditions when sharing Adapted Material; does not classify features, embeddings, or weights. |
| Attribution-NonCommercial 4.0 International / Creative Commons | https://creativecommons.org/licenses/by-nc/4.0/legalcode | Version 4.0; Sections 1 and 2 | Defines NonCommercial and limits licensed rights to non-commercial use; does not establish that a portfolio or specific activity is non-commercial. |
| Attribution-NoDerivatives 4.0 International / Creative Commons | https://creativecommons.org/licenses/by-nd/4.0/legalcode | Version 4.0; Sections 1-2 | Defines Adapted Material and limits sharing adaptations; does not resolve private processing or the legal status of derived model outputs. |
| Attribution-NonCommercial-ShareAlike 4.0 International / Creative Commons | https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode | Version 4.0; Sections 1-3 | Establishes NC and SA conditions for this metadata license; does not grant audio rights or settle the status of model outputs. |
| Attribution-NonCommercial-NoDerivatives 4.0 International / Creative Commons | https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode | Version 4.0; Sections 1-2 | Establishes NC and ND conditions; does not determine whether a planned private transformation or distributed representation is covered. |
| CC License Guidance in the Age of AI / Creative Commons | https://creativecommons.org/cc-license-guidance/ | Reviewed 2026-11-29; page links to guidance publication DOI `10.5281/zenodo.22261032` | Says CC licenses communicate copyright permissions where copyright applies and that many AI uses may fall outside copyright; does not grant or deny permission for this project. |

## Separate license layers

1. **Metadata:** CC BY-NC-SA 4.0 is the recorded metadata license. Its terms do not grant rights to the associated audio.
2. **Audio:** Each track has an individual license, according to the pinned README. No local candidate has a verified audio license, URL, or track page.
3. **Dataset-use condition:** The pinned README limits MTG-Jamendo dataset use to non-commercial research and academic use; other use requires prior written Jamendo authorization.
4. **API:** API terms regulate API access, content display, attribution, requests, and caching. An API license field is evidence to review, not a blanket audio/ML authorization.
5. **Pretrained encoder:** Any encoder's model card and license are separate from the audio license. No weights were downloaded or used.
6. **Research outputs:** Feature vectors, embeddings, model checkpoints, reports, and public repositories each require a separate rights assessment; permission for source access does not automatically settle their distribution.

## Specific unresolved questions

- Are MTG-Jamendo's `TRACK_ID` numeric suffixes guaranteed to equal the current Jamendo API integer IDs?
- Is the documented API test client currently intended to be usable? The single test returned suspended-application code 11.
- What are the current API terms? The linked API terms page is dated 2013-09-17; the current Jamendo Music terms page was dynamic and its operative text was not accessible through the reviewed public page.
- Can a metadata-only response be obtained without returning audio/download URL fields? The read-method docs state returned fields are static.
- Are track pages public without login and stable enough to preserve as evidence?
- Which individual licenses and exact versions apply to the selected tracks, and are there uploader-rights or additional restrictions?
- Do the licenses and dataset terms cover local retention, signal processing, handcrafted features, pretrained embeddings, model training/evaluation, feature/embedding retention, and model-weight publication?
- Does a public code repository, student portfolio, report, or presentation remain within non-commercial research/academic use?
- What deletion and storage controls apply if a pilot is permitted?

## Recommendation

Do not download or process MTG-Jamendo audio yet. Obtain an official identifier/license crosswalk or an authorized, functioning metadata lookup method; confirm current API and dataset terms; then have a qualified reviewer assess the intended operations and individual records. Use the unsent request in [stage13_permission_request_draft.md](stage13_permission_request_draft.md) to request written clarification.

## Primary sources reviewed

All sources accessed 2026-11-29.

- Pinned MTG-Jamendo README: https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md
- MTG-Jamendo documentation: https://mtg.github.io/mtg-jamendo-dataset/
- Pinned audio-license index page: https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt
- Jamendo API tracks documentation: https://developer.jamendo.com/v3.0/tracks
- Jamendo API terms: https://devportal.jamendo.com/api_terms_of_use
- CC BY 4.0: https://creativecommons.org/licenses/by/4.0/legalcode
- CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/legalcode
- CC BY-NC 4.0: https://creativecommons.org/licenses/by-nc/4.0/legalcode
- CC BY-ND 4.0: https://creativecommons.org/licenses/by-nd/4.0/legalcode
- CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode
- CC BY-NC-ND 4.0: https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode
- CC AI licensing guidance: https://creativecommons.org/cc-license-guidance/
