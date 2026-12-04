# ArtistPulse Stage 1.3 - Official Track-License Mechanism

**Review date:** 2026-11-29  
**Project:** ArtistPulse, metadata-only rights research  
**Pinned MTG-Jamendo commit:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`  
**Scope:** Official public documentation and one bounded single-ID metadata API feasibility test (three GET requests to the same ID while inspecting the response). No audio, preview, or new local metadata was acquired.

## Finding

Jamendo's official API documentation describes a track read method that accepts an integer track `id` and supports `include=licenses`. The API documentation therefore describes a possible way to retrieve a license field. It does **not** establish that the identifiers in the acquired MTG-Jamendo TSVs are the same identifier namespace, nor that an API response is sufficient proof of the rights in a particular recording.

The documented read-only test client was used against the numeric suffix of local candidate `track_0000241`. Three GET requests for this same single ID were made while checking why the first command displayed no response body. The next two responses both returned `status=failed`, error code `11`, and the message `Jamendo Api Suspended Application Error: Your application has been suspended, please contact Jamendo`; each returned zero results. The third request was an unnecessary duplicate after the code-11 restriction had already appeared. No further requests were made. No track metadata, license, track URL, audio, or audio URL was returned.

**Conclusion:** A documented API mechanism appears to exist, but it is not operationally verified for ArtistPulse identifiers. Track-ID mapping, current API access terms, track-page accessibility, and exact individual permissions remain unresolved. Do not treat any candidate as cleared.

## What the sources establish

### Official dataset sources

The pinned MTG-Jamendo README says that audio files have individual Creative Commons licenses and points to `audio_licenses.txt` for individual details. The README also states the dataset is solely for non-commercial research and academic use and that other uses require prior written Jamendo authorization.

The official dataset website says additional metadata in `raw.meta.tsv` includes track URLs, titles, album names, and release dates. That file is not among the four locally acquired TSVs. The pinned GitHub page for `audio_licenses.txt` identifies a 12.1 MB file but reports that GitHub cannot render its contents. It was not downloaded in this stage; no bulk license mapping was attempted.

The official README does not define a track-page URL template that can safely be constructed from `TRACK_ID`. The documented existence of `raw.meta.tsv` track URLs is not a mapping for the absent local rows.

### Official track API documentation

Jamendo's `GET /v3.0/tracks` documentation states that:

- `client_id` is required.
- `id` accepts one or more integer track IDs.
- `include=licenses` can include Creative Commons and Jamendo Pro license information.
- Track responses contain `audio` and `audiodownload` URL fields.
- The track method includes an `audiodownload_allowed` flag. That flag describes whether the application may offer a download; it is not a grant of rights for this research workflow.
- The general read-method documentation says returned fields are static and cannot be switched on or off.

The API introduction documents a 35,000-request monthly allowance for non-commercial applications. The authentication page provides a public client ID for testing the read API, but the live request using that test ID failed with a suspended-application response. No other client ID or credential was available or used.

The endpoint is a potential metadata lookup, not an audio authorization mechanism. A successful response may include stream/download URL strings even when the caller does not dereference them. Because the API documentation says returned fields cannot be suppressed, a future request would need explicit permission/terms review and a policy to discard media URLs without following them.

### API terms and limits of the test

The official API Terms of Use page is linked from the API documentation and says it was last modified **2013-09-17**. It states that:

- API content is under Creative Commons licenses, with the selected license indicated on the dedicated Jamendo content page.
- Non-commercial API use is allowed, subject to the terms; commercial use requires contacting Jamendo.
- API use may be limited by request frequency and other restrictions.
- Applications must not be designed to cache API content, except caching reasonably necessary for operation.
- Applications must credit content creators and Jamendo and link each content item to its Jamendo page.

These are API-use terms, not a blanket grant to download, retain, transform, train on, or redistribute the audio. The API terms' 2013 modification date means current applicability should be confirmed before operational use. The current Jamendo Music Terms of Use page was reachable as a dynamic page, but its operative terms were not exposed in the public page text retrieved for this review. No terms were accepted through account creation.

### Track page visibility

The API Terms say the license is indicated on each content's dedicated Jamendo page. This establishes that a page is intended to identify the license; it does **not** establish that every page is publicly accessible without login, that a URL can be constructed from the dataset ID, or that a page's current license can be linked unambiguously to every historical dataset recording. No individual page was visited because the dataset's local rows contain no official track URLs and the API request failed.

## Dataset ID mapping

Local IDs are formatted as strings such as `track_0000241`; the API documents integer IDs. The single test used `241`, obtained by removing the prefix and leading zeroes, solely as a hypothesis. The failed API response did not confirm or disprove that mapping. No official source reviewed here explicitly states that the numeric suffix of this Stage 1.0 `TRACK_ID` is interchangeable with Jamendo API `id`.

The official dataset documentation says the absent `raw.meta.tsv` contains track URLs. That file, the pinned `audio_licenses.txt` contents, and any verified crosswalk were not locally available. No artist-level or track-ID-derived page URL was invented.

## Bounded feasibility test

| Item | Result |
|---|---|
| Local candidate | `track_0000241` |
| Request method | Three HTTPS GETs to the documented Jamendo `/v3.0/tracks/` read endpoint for the same hypothesized `id=241`; each used JSON, `include=licenses`, and a one-result limit |
| Client ID | Public test-only read API ID printed in Jamendo's authentication documentation; no private credential used |
| Response | First command did not display a body; the next two responses were `status=failed`, code `11`, suspended-application error, zero results |
| Audio handling | No audio endpoint was requested; no media URL was returned or followed; no audio was streamed or downloaded |
| Follow-up | No additional track IDs were queried. One redundant same-ID request was made after code 11 appeared while inspecting the response; no calls were made afterward |
| Rights evidence gained | None |

This was a bounded feasibility check, not an attempt to clear the sample track. The request's numeric-ID conversion was not validated because the API returned no record.

## Source register

Sources were reviewed on **2026-11-29**. No publication/update date was displayed for the live documentation pages unless noted.

| Source title / owner | Official URL | Version or date | Relevant evidence | Establishes / does not establish |
|---|---|---|---|---|
| The MTG-Jamendo Dataset / Music Technology Group (MTG) | https://mtg.github.io/mtg-jamendo-dataset/ | Website reviewed 2026-11-29; no page update date shown | Structure: "`raw.meta.tsv`" is described as containing track URLs and titles | Establishes the metadata-file inventory and distribution tooling, not individual rights or permission for the planned ML outputs |
| MTG-Jamendo README / MTG | https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md | Pinned commit `cafd8e20...`; README copyright 2019-2023 | License: "solely for non-commercial research and academic use"; other use requires "prior written authorization" | Establishes dataset-level terms and that individual audio licenses vary; not an individual track clearance |
| Pinned audio license index file / MTG | https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/audio_licenses.txt | Pinned commit; GitHub identifies 12.1 MB; reviewed 2026-11-29 | GitHub: "we can't show files that are this big right now" | Establishes the repository's referenced license-index location, not the file's individual rows or coverage |
| Jamendo API Tracks method / Jamendo S.A. | https://developer.jamendo.com/v3.0/tracks | Live docs reviewed 2026-11-29; no update date shown | Description: "`include` ... display more information ... licenses"; required client ID and integer track ID; stream/download URL fields | Establishes documented API capability, not a successful lookup, dataset-ID equivalence, or audio-use permission |
| Jamendo API Introduction / Jamendo S.A. | https://developer.jamendo.com/v3.0/docs | Live docs reviewed 2026-11-29 | API Terms section links to "Jamendo's Api terms of use" | Establishes API architecture and the official terms link, not authorization for this project |
| Jamendo API Read Methods / Jamendo S.A. | https://developer.jamendo.com/v3.0/read-methods | Live docs reviewed 2026-11-29 | Returned fields are "statically returned" and "cannot switch off/on" | Establishes that response fields cannot be minimized through a documented field selector |
| Jamendo API Authentication / Jamendo S.A. | https://developer.jamendo.com/v3.0/authentication | Live docs reviewed 2026-11-29 | Basic authentication: every call needs a client ID; a client ID is provided "ONLY for TESTING the read api" | Establishes the documented test mechanism; the live API returned a suspended-application error |
| Jamendo API Terms of Use / Jamendo S.A. | https://devportal.jamendo.com/api_terms_of_use | Page says last modified 2013-09-17; reviewed 2026-11-29 | Clauses 3.1, 3.3, 4.1: license indication, non-commercial use, request/cache restrictions, credit/backlink | Establishes terms on that page, not whether they remain current or grant audio/ML rights |
| Jamendo Music Terms of Use / Jamendo S.A. | https://www.jamendo.com/legal/terms-of-use | Dynamic page reviewed 2026-11-29; operative text not exposed in retrieved page | Retrieved page title: "Terms of Use | Jamendo Music"; body was not readable in the retrieved response | Does not establish current website terms for this use |

## Operational decision

An official API endpoint is documented, but the one permitted test failed and no official dataset-to-API identifier crosswalk was found. Track pages and current website terms were not verifiable from the available local evidence. **Individual track-license verification is not operationally feasible for this project at this time without Jamendo restoring/authorizing an API route or providing an official track-ID/license crosswalk and a clear current terms basis.**

No evidence in this report authorizes audio acquisition or processing.
