# ArtistPulse Stage 1.5.1 - FMA License Declaration Provenance Research

**Access date:** 2026-12-03

## Conclusion

The official FMA repository and metadata-generation scripts show that `track__license` is populated by crawling the official FMA public API and storing returned track metadata in `raw_tracks.csv`, then flattening that table into `tracks.csv`. It is an official metadata field, but the available evidence is a track declaration/label, not independent rights-holder authority or a track-specific license URL.

## Primary sources

| Source | Official URL | Access date | Relevant evidence | Proves | Does not prove |
|---|---|---|---|---|---|
| FMA README | https://github.com/mdeff/fma/blob/master/README.md | 2026-12-03 | Metadata archive contains per-track metadata; code/data examples; FMA does not hold audio copyright. | Metadata archive and API provenance context. | Per-track current grant or rights-holder identity. |
| FMA creation notebook | https://raw.githubusercontent.com/mdeff/fma/master/creation.ipynb | 2026-12-03 | Says raw tables are collected from the public API and generates `tracks.csv`. | Raw metadata originated through FMA API collection. | Independent verification or URL capture. |
| FMA creation script | https://raw.githubusercontent.com/mdeff/fma/master/creation.py | 2026-12-03 | `download_metadata()` calls `utils.FreeMusicArchive.get_all()` and writes raw tracks/albums/artists/genres. | Exact metadata-generation path. | Whether API display or rights holder is authoritative for ML use. |
| FMA API utility | https://raw.githubusercontent.com/mdeff/fma/master/utils.py | 2026-12-03 | `_get_data()` requests `https://freemusicarchive.org/api/get/<dataset>s.json` and stores the returned row. | The historical dataset value was API-fetched. | A separate canonical license URL or rights-holder status. |
| FMA License Guide | https://freemusicarchive.org/License_Guide | 2026-12-03 | Artists upload music and select an individual license; FMA cannot alter or license original work. | FMA is not the rights holder and the track page is the intended license display. | That this metadata snapshot equals the current track page or grant. |
| FMA FAQ | https://freemusicarchive.org/faq | 2026-12-03 | A specific track page has a license attached and users should consult the song page. | Track-page evidence would be the relevant official display. | No track-specific page verification was performed here. |
| CC0 deed | https://creativecommons.org/publicdomain/zero/1.0/ | 2026-12-03 | Canonical CC0 1.0 language distinguishes dedication from work status. | Meaning of an exact CC0 1.0 identifier. | That the artist was authorized or that FMA's label is independently confirmed. |
| PDM deed | https://creativecommons.org/publicdomain/mark/1.0/deed.en | 2026-12-03 | PDM identifies a work as free of known copyright restrictions, not a waiver by a rights holder. | Meaning of Public Domain Mark. | Jurisdictional status or rights-holder authority. |
| CC BY 4.0 | https://creativecommons.org/licenses/by/4.0/ | 2026-12-03 | Attribution, sharing, adaptation and commercial-use terms for exact 4.0. | Exact-version legal-text meaning. | Applicability of 4.0 to a track labeled only generically or under another version. |
| CC BY-SA 4.0 | https://creativecommons.org/licenses/by-sa/4.0/ | 2026-12-03 | Attribution and ShareAlike terms for exact 4.0. | Exact-version legal-text meaning. | Applicability to recordings with no explicit version or no track-page evidence. |

## Provenance finding

The raw value represents a declaration/label recorded in the official FMA metadata snapshot. The `track__license` field is not evidence that FMA or Creative Commons independently verified ownership, authority, jurisdiction, or the current applicability of the declaration. For exact versions, the local label may identify a license family and version. Generic or custom labels remain family-only, legacy or unknown.

The historical API utility can provide returned fields, but this audit did not call the API or track pages and did not obtain a key. No exact track-page URL or license URL is constructed.

## Unresolved written questions

1. Does the rights holder authorize the exact intended ML use, including training, embeddings, derivative weights and redistribution?
2. Is the recording-level declaration current and applicable to this track ID, artist and album?
3. For generic/legacy labels, what exact identifier and version is intended?
4. For CC BY-SA, must project outputs or weights be distributed under compatible terms?
5. For CC0/Public Domain, can the rights holder and jurisdictional status be documented?
