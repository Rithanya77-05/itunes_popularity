# ArtistPulse Stage 1.5.3 - Corrected Register Audit

**Audit date:** 2026-12-03

## Integrity reconciliation

| Check | Result |
| --- | --- |
| Selected rows | 2997 (2997 unique) |
| Stage 1.5 rows | 2997 (2997 unique) |
| Stage 1.5.1 rows | 2997 (2997 unique) |
| Stage 1.5.2 rows | 2997 (2997 unique) |
| Corrected rows | 2997 (2997 unique) |
| All track-ID sets match | True |
| Artist IDs match original metadata | True |
| Titles match original metadata | True |
| Genres match original metadata | True |
| Raw license values match original metadata | True |


## Classification totals

| Classification | Tracks |
| --- | --- |
| CC0 | 1 |
| CC_BY | 197 |
| CC_BY_SA | 75 |
| GENERIC_PUBLIC_DOMAIN_CLAIM | 4 |
| NC_RESTRICTED | 1462 |
| ND_RESTRICTED | 1246 |
| OTHER_OR_CUSTOM | 12 |


## Pool reconciliation

| Pool | Tracks | Artists |
| --- | --- | --- |
| Pool A | 273 | 172 |
| Pool B | 198 | 119 |


Every corrected row has exactly one track ID and preserves the exact `track__license` string.

## SHA-256 new-output hashes

| New output | SHA-256 |
| --- | --- |
| data/manifests/fma_stage153_corrected_license_register.csv | 6d5fe74b5fecca69d5e63fb0a90e96137278d857e70b36227a006b6becba2c94 |
| reports/week4/stage153_corrected_license_policy.md | 6f4512e7918a03a0c9fd04ab027a3a483eccf763c5f0471541efe99f1f736ba9 |
| reports/week4/stage153_rights_and_ml_use_assessment.md | a2ce58c7df911d29270c9557022f1cda2b011d903834dd8371073a3c7eb29def |
| reports/week4/stage153_artist_disjoint_feasibility.md | e412e3ec6150fb767a9306323a76a5035ff24d6c6c097116306c3b13024343c2 |
| reports/week4/stage153_final_readiness_decision.md | 8d61eadf93f553945ee75c70fd25b0ade01aee77cd92f87c1514856ad38880de |
| scripts/build_fma_corrected_license_register.py | ce027eac395f6a67e33e05cf4940f67a2aba9f44d71bc8c720bc5b6a198e281d |
| src/artistpulse/data/fma_corrected_license_register.py | 52aab2b49aad810c1fbe6ed5c3de5139d3344c5d45b6b766937beaf89f724ac5 |
| tests/test_fma_corrected_license_register.py | 823c66cf3ea1818f648c9423feaaa35efccde17d3cf8cc746d7c15802bc440f6 |

