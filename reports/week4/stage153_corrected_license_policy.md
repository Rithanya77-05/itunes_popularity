# ArtistPulse Stage 1.5.3 - Corrected License Policy

**Policy date:** 2026-12-03

## Final adjudication policy

The corrected baseline uses only exact raw license text. It does not promote generic public-domain text, custom/legacy text, missing values or unknown values.

### Corrected classifications

- `CC0`
- `PUBLIC_DOMAIN_MARK`
- `GENERIC_PUBLIC_DOMAIN_CLAIM`
- `CC_BY`
- `CC_BY_SA`
- `NC_RESTRICTED`
- `ND_RESTRICTED`
- `OTHER_OR_CUSTOM`
- `UNKNOWN_OR_UNVERIFIABLE`

### Pool rules

- Pool A: explicit `CC0`, `CC_BY`, or `CC_BY_SA`.
- Pool B: explicit `CC0` or `CC_BY`.
- Generic `Public Domain`, public-domain status without explicit evidence, Public Domain Mark without separate justification, NC, ND, custom/legacy, unknown and missing values are excluded.

## Independent recomputation

The Stage 1.5.2 expected counts are verified directly from `tracks.csv`:

- Pool A: 273 tracks, 172 artists.
- Pool B: 198 tracks, 119 artists.
- Of 277 Stage 1.5 `UNVERIFIABLE` rows:
  - `CC_BY`: 197
  - `CC_BY_SA`: 75
  - `CC0`: 1
  - `GENERIC_PUBLIC_DOMAIN_CLAIM`: 4

No license version is inferred for generic or family-only labels.

The corrected register is [fma_stage153_corrected_license_register.csv](../../data/manifests/fma_stage153_corrected_license_register.csv).
