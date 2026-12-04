# ArtistPulse Stage 1.5.2 - Artist-Disjoint Feasibility

**Audit date:** 2026-12-03

No split was created or modified. The threshold for this preliminary check is explicitly defined as: a genre must have at least three independent candidate artists to support a standard non-overlapping train/validation/test partition with one or more artists per partition. This is a technical minimum, not a rights threshold or a recommended experiment size.

## Pool A

| Genre | Tracks | Independent artists | Artists spanning genres | Duplicate artist/title rows | Preliminary three-partition feasibility |
| --- | --- | --- | --- | --- | --- |
| Electronic | 53 | 44 | 2 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Experimental | 39 | 37 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Folk | 12 | 8 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Hip-Hop | 62 | 28 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Instrumental | 53 | 19 | 4 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| International | 14 | 9 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Pop | 5 | 3 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Rock | 35 | 29 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |


## Pool B

| Genre | Tracks | Independent artists | Artists spanning genres | Duplicate artist/title rows | Preliminary three-partition feasibility |
| --- | --- | --- | --- | --- | --- |
| Electronic | 37 | 31 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Experimental | 30 | 29 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Folk | 10 | 6 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Hip-Hop | 48 | 19 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Instrumental | 41 | 15 | 2 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| International | 8 | 3 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Pop | 1 | 1 | 0 | 0 | NOT_PLAUSIBLE_FOR_STANDARD_THREE_PARTITION |
| Rock | 23 | 18 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |


## Interpretation

- **Metadata feasibility:** only these upper-bound counts are assessed.
- **Rights evidence feasibility:** no individual track has track-page evidence or rights-holder authority confirmation.
- **Human approval:** none exists.
- **Final experiment authorization:** unavailable.

All candidate artists and duplicates must be rechecked after rights review. Multi-genre artists can force overlap if they are assigned to more than one partition; duplicate artist/title rows can duplicate evidence and require resolution.
