# ArtistPulse Stage 1.5 - FMA Track-Level License Recovery

**Audit date:** 2026-11-30
**Scope:** Metadata-only license classification for the 2,997 surviving tracks in `fma_selected_3000.csv`. No FMA audio or previews were downloaded or followed.

## 1. Available FMA metadata fields

The official local FMA metadata source is `data/raw/fma/fma_metadata/fma_metadata/tracks.csv`, from the checksum-identified metadata archive:

- URL: https://os.unil.cloud.switch.ch/fma/fma_metadata.zip
- Recorded SHA-1: `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`

The relevant flat fields verified in the existing parser are:

| Meaning | FMA field |
|---|---|
| Track ID | `track_id` index |
| Artist ID | `artist__id` |
| Track title | `track__title` |
| Top genre | `track__genre_top` |
| Album ID | `album__id` |
| Duration | `track__duration` |
| Raw human-readable license | `track__license` |
| Official subset/split | `set__subset`, `set__split` |
| Source or attribution text | `track__information`, artist fields and website fields are descriptive only |

The fields do not contain a per-track license URL, rights-holder identity, dedicated track-page URL or evidence-verification date. FMA's README says the metadata and features are distributed for research, while each MP3 is licensed by its artist.

## 2. Official source verification

Primary sources:

- FMA repository: https://github.com/mdeff/fma
- FMA README: https://github.com/mdeff/fma/blob/master/README.md
- FMA MIT license for repository code only: https://raw.githubusercontent.com/mdeff/fma/master/LICENSE.txt
- CC license overview: https://creativecommons.org/share-your-work/cclicenses/
- CC0: https://creativecommons.org/publicdomain/zero/1.0/
- CC BY: https://creativecommons.org/licenses/by/4.0/
- CC BY-SA: https://creativecommons.org/licenses/by-sa/4.0/
- CC BY-NC: https://creativecommons.org/licenses/by-nc/4.0/
- CC BY-ND: https://creativecommons.org/licenses/by-nd/4.0/
- CC BY-NC-SA: https://creativecommons.org/licenses/by-nc-sa/4.0/
- CC BY-NC-ND: https://creativecommons.org/licenses/by-nc-nd/4.0/

These sources describe license families but do not map an individual FMA recording to its license authority or current grant.

## 3. Classification method

The register uses exact raw `track__license` text for:

- `CC0` detection
- Public Domain/PD Mark detection
- Attribution
- Attribution-ShareAlike
- Attribution-NonCommercial
- Attribution-NoDerivatives
- legacy/custom labels

No row is promoted to verified because no authoritative track-specific rights page or license URL is present.

Primary categories were deliberately mutually exclusive:

- `CC0_VERIFIED`: no rows
- `PUBLIC_DOMAIN_VERIFIED`: no rows
- `CC_BY_VERIFIED`: no rows
- `CC_BY_SA_VERIFIED`: no rows
- `CC_NC_RESTRICTED`: 1,462 rows
- `CC_ND_RESTRICTED`: 1,246 rows
- `OTHER_LICENSE`: 12 rows
- `MISSING_LICENSE`: 0 rows
- `UNVERIFIABLE`: 277 rows

Rows with non-commercial or no-derivatives text remain `UNVERIFIABLE` for track-level evidence and are simultaneously screened into restricted categories. This does not mean they are cleared restrictions: it means the raw label is sufficiently identified for screening, but not verified as a recording-level grant.

## 4. Register

The auditable recovery register is [fma_track_license_recovery.csv](../../data/manifests/fma_track_license_recovery.csv).

It contains one row for each of the 2,997 tracks in `fma_selected_3000.csv`. It retains the track ID, artist ID, title, genre, raw license text, normalized license family, version, blank track/license URL fields, evidence source, conservative statuses and verification date.

No track-level URL was constructed. No per-track rights holder was invented.

## 5. Pools

Pool A (CC0/Public Domain + CC BY + CC BY-SA):

- **0 tracks**
- **0 artists**

Pool B (CC0/Public Domain + CC BY):

- **0 tracks**
- **0 artists**

Both pools are empty because no individual license grant was verified. Pool B would be preferred if evidence later becomes available because it excludes ShareAlike obligations, but that preference does not create an eligible pool now.

