# Stage 1.4 - Rights Comparison Matrix

**Scope:** Rights evidence only. No conclusion below authorizes acquisition or processing.

## Status key

- **VERIFIED-PERMITTED:** official primary-source terms explicitly cover the stated dataset-level activity.
- **CONDITIONALLY-PERMITTED:** an official term supports a limited path, but track-level evidence or other conditions remain.
- **UNRESOLVED:** permission could not be established for the exact activity.
- **VERIFIED-RESTRICTED:** official terms restrict the activity.

## Cross-dataset rights separation

| Dataset | Metadata license | Individual audio license | Dataset access terms | Download permission | Signal processing | ML training | Embedding generation/retention | Feature/embedding sharing | Trained model distribution | Commercial deployment |
|---|---|---|---|---|---|---|---|---|---|---|
| FMA | CC/mixed track metadata | Individual track licenses | Official archive | Conditioned on track license | UNRESOLVED until eligible subset | UNRESOLVED for mixed rights; subset may establish | UNRESOLVED | UNRESOLVED | UNRESOLVED | Track- and license-specific |
| GTZAN | UNKNOWN | UNKNOWN | Archive availability only | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED |
| MagnaTagATune | UNKNOWN | UNKNOWN | Host archive | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED |
| MTG-Jamendo | CC BY-NC-SA 4.0 | Mixed/unknown at track level | NC research/academic only; written authorization for other use | UNRESOLVED for every local candidate | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | VERIFIED-RESTRICTED |
| MusicCaps | Captions/CSV terms unknown | YouTube recording rights unknown | Identifier CSV | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED | UNRESOLVED |
| NSynth | Dataset metadata/license | CC BY 4.0 dataset grant | Open official download | VERIFIED-PERMITTED subject to CC terms | CONDITIONALLY-PERMITTED | CONDITIONALLY-PERMITTED | UNRESOLVED for model/encoder licenses | Attribution applies; derived-work status may need review | Dataset license alone is not separate encoder/model rights clearance | Permitted under CC BY subject to attribution |
| MedleyDB | MIT code; dataset metadata is separate | CC BY-NC-SA 4.0 at Zenodo for dataset | Request-gated academic access | CONDITIONALLY-PERMITTED for approved non-commercial research | CONDITIONALLY-PERMITTED | UNRESOLVED for exact workflow | UNRESOLVED | ShareAlike and NC require review | UNRESOLVED | VERIFIED-RESTRICTED |
| TinySOL | CC BY 4.0 | CC BY 4.0 dataset grant | Open official Zenodo record | VERIFIED-PERMITTED subject to CC terms | CONDITIONALLY-PERMITTED | CONDITIONALLY-PERMITTED | Dataset grant does not clear a pretrained encoder/model license | Attribution required; share status may depend on output | Dataset grant alone does not license a third-party encoder or every output | Permitted under CC BY subject to attribution |
| Slakh2100 | CC BY 4.0 | CC BY 4.0 dataset grant for released data | Open Zenodo record | VERIFIED-PERMITTED subject to CC terms | CONDITIONALLY-PERMITTED | CONDITIONALLY-PERMITTED | Dataset grant does not clear each source sample or encoder | Attribution required | Unresolved for model licenses/third-party components | Permitted under dataset CC BY subject to attribution |

## Critical conclusions

1. Public or request-gated access is not an audio license. GTZAN and MedleyDB demonstrate the distinction.
2. MTG-Jamendo is metadata-clearly licensed but audio-unresolved. A successful API flag or metadata license would not clear storage, processing, embeddings or model publication.
3. FMA is the only primary genre-relevant alternative with a strong track-level license field, but it is mixed and a subset must be identified track by track.
4. NSynth, TinySOL and Slakh2100 have clear dataset licenses, but their rights clarity is not sufficient for ArtistPulse's genre/artist-native task.
5. MusicCaps has no distributed audio in the published metadata source and cannot be recommended for audio acquisition without a rights-verified audio mechanism.
6. MagnaTagATune and GTZAN remain unresolved despite public archives.
7. No pretrained encoder/model license was reviewed or downloaded.

## Individually verified eligible subset feasibility

| Dataset | Realistic subset-identification method | Current result |
|---|---|---|
| FMA | Use official per-track license field plus original track source metadata and verify exact recording/license/availability; exclude unknown, missing or conflicting values | Possible; local small metadata has 5 missing licenses and no subset has been verified |
| MTG-Jamendo | Obtain authoritative track/license crosswalk and track evidence; map exact local TRACK_ID to it | No operational mechanism established; API test failed; eligible subset 0 |
| MedleyDB | Zenodo access plus individual dataset terms; verify performer/composer rights and output restrictions | Not identified; request-gated and NC-SA |
| Other candidates | Track/file-level official rights registry or a written platform grant | No verified registry established |

## Primary sources

- FMA README/LICENSE: https://github.com/mdeff/fma and https://raw.githubusercontent.com/mdeff/fma/master/LICENSE.txt
- MTG-Jamendo pinned README: https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md
- CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode
- CC BY 4.0: https://creativecommons.org/licenses/by/4.0/legalcode
- NSynth: https://magenta.tensorflow.org/datasets/nsynth
- MedleyDB Zenodo: https://zenodo.org/records/1649325
- TinySOL Zenodo record: https://zenodo.org/records/3685367
- Slakh2100 Zenodo record: https://zenodo.org/records/4599666

