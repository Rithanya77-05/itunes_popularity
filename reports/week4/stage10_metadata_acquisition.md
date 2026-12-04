# ArtistPulse Stage 1.0 — MTG-Jamendo Metadata Acquisition

**Acquisition date:** 2026-11-29  
**Pinned source commit:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`  
**Scope:** Metadata only. No audio, audio previews, models, embeddings, or supplementary datasets were downloaded. No packages were installed and no existing FMA or Stage 0.6–0.9 artifacts were modified.

## Approval and license scope

The Stage 0.9 approval is consistent with the Stage 0.8 recommendation: this acquisition is limited to metadata for non-commercial research/academic use. The pinned official README states that metadata is CC BY-NC-SA 4.0 and the dataset is solely for non-commercial research/academic use; other use requires prior written Jamendo authorization. Attribution and applicable ShareAlike obligations must be retained. This acquisition does not authorize audio use, commercial use, or distribution of embeddings or trained weights.

The four TSVs below contain track/artist IDs, paths, duration and tags or the corresponding official split membership. `PATH` is text metadata; the referenced MP3 files were not fetched. We did not acquire the separate track-title/source-URL metadata, audio-license index, category statistics, or mood-only subset because they are unnecessary for this metadata integrity and split audit.

## Pre-download checks

Before transfer, each immutable raw URL was recorded in the manifest and checked with an HTTP HEAD request. All returned status 200, `text/plain; charset=utf-8`, and the exact byte size listed by the pinned Git tree. Each file was confirmed to be a TSV metadata file. Destinations were confirmed absent; no existing file was overwritten.

The official Git tree exposes Git blob SHA-1 IDs, not SHA-256 checksums. The SHA-1 IDs were verified against downloaded bytes using the Git blob-object formula (equivalent to `git hash-object --no-filters`). Local SHA-256 values were independently computed and are recorded in the manifest. The ordinary Git hash command initially applied a local filter and produced a different value; the raw-byte/no-filter verification matched the pinned official blob for every file. No data was altered.

## Acquired files and verification

All paths below are relative to `D:\music`.

| File | Local path | Data rows | Official size (bytes) | Local size (bytes) | Pinned Git blob SHA-1 | Local SHA-256 | Verification |
|---|---|---:|---:|---:|---|---|---|
| `raw_30s_cleantags_50artists.tsv` | `data/mtg_jamendo/metadata/raw/raw_30s_cleantags_50artists.tsv` | 55,609 | 7,807,534 | 7,807,534 | `bedb85a7516209d5c30f41557fc189aec415a5ff` | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | PASS |
| `autotagging-train.tsv` | `data/mtg_jamendo/metadata/raw/autotagging-train.tsv` | 32,859 | 4,461,782 | 4,461,782 | `95f6147112b8ce3f1e42e27bf30f051e758d5b99` | `3b6766ee0a0aea01fa2c2c34769cb3873c0adc04378bba35912edad37077f42b` | PASS |
| `autotagging-test.tsv` | `data/mtg_jamendo/metadata/raw/autotagging-test.tsv` | 11,565 | 1,611,903 | 1,611,903 | `6a14702bb012bfef3870323ca156390803f5db2f` | `c80e43416e89afc0b2656848e9d4d6f076ca0426003d7e0148ac8cdc6254d366` | PASS |
| `autotagging-validation.tsv` | `data/mtg_jamendo/metadata/raw/autotagging-validation.tsv` | 11,101 | 1,680,437 | 1,680,437 | `f11c65500e63eb8a63c775f470071db9ecc12360` | `b93639bc4f716148e7a41e35e9a1d73058a0b9e65c1cc723b66e9e72726072a7` | PASS |

**Total acquired:** 15,561,656 bytes. All four files matched both their official byte size and pinned Git blob SHA-1.

## Official immutable source URLs

- [Full cleaned/tag-filtered metadata](https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/raw_30s_cleantags_50artists.tsv)
- [Official split-0 train](https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-train.tsv)
- [Official split-0 test](https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-test.tsv)
- [Official split-0 validation](https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/splits/split-0/autotagging-validation.tsv)

## Acquisition manifest

The machine-readable manifest is [data/mtg_jamendo/metadata/acquisition_manifest.json](../../data/mtg_jamendo/metadata/acquisition_manifest.json). It records each immutable URL, pinned commit, download timestamp, file size, local SHA-256, official Git blob SHA-1, metadata license, and verification result. The official source does not publish an expected SHA-256 for these repository blobs; the manifest records that field as null rather than inventing a value.

## Acquisition result

The exact minimum metadata set needed for track/artist/tag checks and comparison with official train/test/validation membership was acquired and verified. All four files parsed as UTF-8 TSVs. Further integrity, multi-label, and feasibility findings are in the [metadata integrity audit](stage10_metadata_integrity_audit.md) and [dataset feasibility report](stage10_dataset_feasibility.md).

## Sources

- [Pinned official README and license statement](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md)
- [Pinned commit](https://github.com/MTG/mtg-jamendo-dataset/commit/cafd8e20c265ed84f1e61f1c875327971f43a62f)
- [Pinned repository tree and blob metadata](https://api.github.com/repos/MTG/mtg-jamendo-dataset/git/trees/cafd8e20c265ed84f1e61f1c875327971f43a62f?recursive=1)
- [CC BY-NC-SA 4.0 legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)
