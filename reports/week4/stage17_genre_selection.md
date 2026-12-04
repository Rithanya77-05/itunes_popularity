# ArtistPulse Stage 1.7 - Practical Genre Selection

**Selection date:** 2026-12-03

## Pool A metadata-screened genre table

| Genre | Available tracks | Unique artists | Rights status | Recommended |
|---|---:|---:|---|---|
| Electronic | 53 | 44 | METADATA_SCREENED_ONLY | YES |
| Experimental | 39 | 37 | METADATA_SCREENED_ONLY | YES |
| Folk | 12 | 8 | METADATA_SCREENED_ONLY | YES |
| Hip-Hop | 62 | 28 | METADATA_SCREENED_ONLY | YES |
| Instrumental | 53 | 19 | METADATA_SCREENED_ONLY | YES |
| International | 14 | 9 | METADATA_SCREENED_ONLY | YES |
| Pop | 5 | 3 | METADATA_SCREENED_ONLY | NO |
| Rock | 35 | 29 | METADATA_SCREENED_ONLY | YES |

## Selection decision

Recommended practical metadata design: **seven genres**, excluding Pop.

- Seven genre tracks: 268
- Unique artists: 169
- Lowest included genre: Folk, 12 tracks / 8 artists
- Lowest practical artist threshold: Folk and International both support only metadata-level three-partition analysis

Pop is excluded because only 5 tracks and 3 artists remain. International is retained for a seven-genre plan because it has 14 tracks and 9 artists. It is still not rights-cleared.

A six-genre design excluding Pop and International would contain 254 tracks and 161 unique artists. It is technically feasible but removes useful class coverage and is therefore not the preferred planning set.

No set can be described as rights-supported. The recommended row means “best planned test set after a future rights review,” not “eligible.”
