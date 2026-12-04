# ArtistPulse Stage 1.5 - Track License Statistics

**Candidate cohort:** 2,997 surviving tracks in `fma_selected_3000.csv`

## Overall category counts

| Primary category | Tracks | Unique artists |
|---|---:|---:|
| CC0_VERIFIED | 0 | 0 |
| PUBLIC_DOMAIN_VERIFIED | 0 | 0 |
| CC_BY_VERIFIED | 0 | 0 |
| CC_BY_SA_VERIFIED | 0 | 0 |
| CC_NC_RESTRICTED | 1,462 | 914 |
| CC_ND_RESTRICTED | 1,246 | 765 |
| OTHER_LICENSE | 12 | 8 |
| MISSING_LICENSE | 0 | 0 |
| UNVERIFIABLE | 277 | 176 |

The category counts are mutually exclusive. NC and ND rows are not separately counted by genre because the register assigns one primary category; a BY-NC-ND label is primary-classified as ND-restricted.

## Per-genre statistics

| Genre | Total tracks | Unique artists | CC0/PD verified | CC BY verified | CC BY-SA verified | NC-restricted label | ND-restricted label | Other license | Missing license | Unverifiable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Electronic | 374 | 280 | 0 | 0 | 0 | 241 | 79 | 1 | 0 | 53 |
| Experimental | 374 | 367 | 0 | 0 | 0 | 217 | 117 | 0 | 0 | 40 |
| Folk | 375 | 192 | 0 | 0 | 0 | 143 | 220 | 0 | 0 | 12 |
| Hip-Hop | 375 | 160 | 0 | 0 | 0 | 166 | 145 | 2 | 0 | 62 |
| Instrumental | 375 | 102 | 0 | 0 | 0 | 199 | 122 | 0 | 0 | 54 |
| International | 375 | 204 | 0 | 0 | 0 | 120 | 234 | 5 | 0 | 16 |
| Pop | 375 | 234 | 0 | 0 | 0 | 227 | 143 | 0 | 0 | 5 |
| Rock | 374 | 336 | 0 | 0 | 0 | 149 | 186 | 4 | 0 | 35 |
| **Total** | **2,997** | **1,826** | **0** | **0** | **0** | **1,462** | **1,246** | **12** | **0** | **277** |

The “unverifiable” column counts rows whose primary category is `UNVERIFIABLE`. NC/ND/other labels remain separately screened and also lack track-level evidence.

## Evidence coverage

- Tracks with an original non-empty license label: 2,997
- Tracks with missing original license: 0 in the selected cohort
- Tracks with CC0 raw labels: 1
- Tracks with raw Public-Domain-style labels: 4
- Tracks with individually verified rights evidence: 0
- Tracks with individually verified license URL: 0
- Tracks eligible for Pool A: 0
- Tracks eligible for Pool B: 0

Source: [FMA track license recovery register](../../data/manifests/fma_track_license_recovery.csv), local FMA `tracks.csv`, and the existing metadata archive manifest.

