# ArtistPulse Stage 1.8 - Artist-Disjoint Feasibility

**Audit date:** 2026-12-03

## Historical split artist overlap

- Train versus validation: 0 candidate artists
- Train versus test: 0 candidate artists
- Validation versus test: 0 candidate artists

## Seven-genre candidate feasibility

The candidate set has at least 3 independent artists in every proposed genre. Folk has 8, International has 9 and Pop is excluded. Every candidate track already has a feature row.

Four candidate artists span multiple of the seven genres. A future split must keep these artists in one partition and out of cross-genre partitions.

## Six-genre comparison

Removing International and Pop directly yields 254 tracks and 161 unique artists. Pop is already excluded by the seven-genre proposal, so only International reduction is the incremental change.

The six-genre set is slightly more concentrated, but it is not technically necessary and discards valid metadata-screened coverage. Rights remains the primary blocker in either case.

## Decision

Technical readiness for seven genres: `TECHNICALLY_READY_WITH_REDUCED_GENRES`. A new artist-disjoint split is technically constructible, but not from rights-cleared candidates.
