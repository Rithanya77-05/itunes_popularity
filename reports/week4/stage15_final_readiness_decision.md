# ArtistPulse Stage 1.5 - Final Readiness Decision

**Decision date:** 2026-11-30

## Finding

The metadata contains 2,997 surviving selected tracks and human-readable `track__license` text, but no track-specific rights evidence, license URL or rights-holder verification.

## Pool findings

| Pool | Tracks | Artists | Status |
|---|---:|---:|---|
| A - CC0/Public Domain + CC BY + CC BY-SA | 0 | 0 | No individually verified records |
| B - CC0/Public Domain + CC BY | 0 | 0 | No individually verified records |

Pool B remains preferable for future rights-simple reuse if track-level evidence is later obtained.

## Artist-disjoint finding

No rights-verified artist-disjoint pool exists. The historical FMA manifest has 1,826 artists and no artist overlap in its historical partitions, but that is technical metadata evidence only and not a license clearance.

## Official-source conclusion

FMA's repository distinguishes metadata and recording licensing. The local `track__license` field is a human-readable screening label, not a per-track authoritative evidence record. Public download availability is not permission for processing, ML training, embedding, distribution or commercial use.

## Tests and integrity

Exact test command:

```text
.\\.venv\\Scripts\\python.exe -m pytest tests/test_fma_license_recovery.py tests/test_metadata_parsers.py tests/test_mtg_license_audit.py tests/test_mtg_metadata.py tests/test_mtg_metadata_eda.py tests/test_selection_and_split.py -q
```

Result: **51 passed, 0 failed, 0 skipped, 28.27 seconds**.

No package was installed and no dependency or project configuration was changed.

## Historical integrity

No independent Stage 1.5 starting-baseline snapshot was available for protected files. The following actual current-state hashes were recorded:

| File | SHA-256 |
|---|---|
| `data/manifests/fma_selected_3000.csv` | `AF1E3BCBE641F25B0BCA5DF04869247686A8322B2C25532A72E3DD3C91E87BD4` |
| `data/manifests/fma_track_license_recovery.csv` | `16D6F7804F7D6CD38B76F3869268C6FB82C0EC5264576DABCB1B4A94321AF2` |
| `data/raw/fma/fma_metadata/fma_metadata/tracks.csv` | `F73260FD112B8CD42BCD4F7C8918FC66B19D9D4C7B97F4FAEDCE524B59E95D6B` |

The hashes for `fma_track_license_recovery.csv` and source code are newly created and not historical baseline values.

Protected-state verification:

- Original FMA benchmark manifests: no modifications were made
- Historical FMA feature datasets: no modifications were made
- Original model artifacts and evaluation reports: no modifications were made
- MTG-Jamendo metadata TSVs and license register: no modifications were made
- Week 1-3 reports: no modifications were made
- No FMA audio or preview was downloaded
- No audio asset or model weight was added
- No feature or embedding was generated
- No training or evaluation was run
- No package or dependency was installed

Because no independent before/after baseline exists, historical integrity is limited to the change scope documented above. It is not claimed that a hash comparison against a pre-Stage-1.5 baseline was verified.

## Remaining evidence needed

1. An authoritative track-specific source or written track-license record for every candidate.
2. Exact license identifier and version.
3. Rights-holder authority and attribution text.
4. Confirmation of intended local storage, processing, training and embedding use.
5. Confirmation of feature/embedding sharing and trained-model publication.
6. Commercial-use authorization if deployment is intended.
7. Artist-disjoint recalculation after only verified tracks remain.

## Final readiness status

# INSUFFICIENT VERIFIED TRACKS

No candidate track is individually verified, and Pool A and Pool B are both empty. No limited audio pilot is authorized.
