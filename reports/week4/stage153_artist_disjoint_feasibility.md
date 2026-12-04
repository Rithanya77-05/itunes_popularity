# ArtistPulse Stage 1.5.3 - Artist-Disjoint Feasibility

**Assessment date:** 2026-12-03

No splits are created. A genre is marked possible at metadata level only if it has at least three independent candidate artists, allowing one or more artist(s) per train/validation/test partition; this is a technical minimum, not a rights threshold.

## Pool A

| Genre | Tracks | Artists | Artists spanning genres | Duplicate artist/title rows | Technical feasibility |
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

| Genre | Tracks | Artists | Artists spanning genres | Duplicate artist/title rows | Technical feasibility |
| --- | --- | --- | --- | --- | --- |
| Electronic | 37 | 31 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Experimental | 30 | 29 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Folk | 10 | 6 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Hip-Hop | 48 | 19 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Instrumental | 41 | 15 | 2 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| International | 8 | 3 | 1 | 0 | POSSIBLE_AT_METADATA_LEVEL |
| Pop | 1 | 1 | 0 | 0 | NOT_PLAUSIBLE_FOR_STANDARD_THREE_PARTITION |
| Rock | 23 | 18 | 0 | 0 | POSSIBLE_AT_METADATA_LEVEL |


Multi-genre artist overlap and duplicate artist/title rows can prevent clean partitioning. Rights clearance remains unresolved, so all results are technical metadata feasibility only.
