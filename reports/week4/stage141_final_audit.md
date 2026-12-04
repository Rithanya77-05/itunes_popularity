# ArtistPulse Stage 1.4.1 - Final Report Evidence Audit

**Audit date:** 2026-11-30
**Scope:** Independent documentary and integrity review only. No acquisition, extraction, training, evaluation, package installation, or configuration change was performed.

## Executive determination

The Stage 1.4 recommendation is **supported with minor documentation corrections**:

- FMA is the most technically reusable ArtistPulse candidate and is the strongest weighted candidate for the project direction.
- FMA is not rights-cleared by the Stage 1.4 evidence.
- The recommendation does not promote FMA to audio-experiment eligibility; it correctly proposes a newly verified track subset.
- The current report set does not establish written permission for any proposed FMA subset or for MTG-Jamendo.
- The readiness status is therefore appropriate.

Primary source review found no evidence that public availability, archive access, or a track license field alone establishes all ArtistPulse activities. The current conclusion remains:

**CONDITIONALLY SUITABLE - WRITTEN PERMISSION REQUIRED**

## 1. Report-by-report review

### stage14_dataset_candidate_research.md

- **Complete:** all nine candidates are covered.
- **Coverage:** FMA, GTZAN, MagnaTagATune, MTG-Jamendo, MusicCaps, NSynth, MedleyDB, TinySOL and Slakh2100 have official or candidate official sources.
- **Statistics:** source-derived counts are supplied where available. Unknown artist IDs/counts and rights are labelled `UNKNOWN` or `UNRESOLVED`.
- **Rights separation:** the report distinguishes mixed track licenses, dataset terms and individual track evidence.
- **Corrections needed:**
  - GTZAN is not linked to an authoritative current rights page or track-artist registry; the Stage 1.4 entry should remain `UNRESOLVED`, which it does.
  - The MagnaTagATune entry relies partly on a community mirror and the HTTP host. A clip-to-artist and exact rights source should be treated as unverified.
  - FMA statistics in the report reflect source descriptions, but the README/paper text and the present repository hierarchy need reconciliation on the exact genre count: 161 in README text, 163 in repository metadata structure. This does not invalidate track/artist feasibility.
  - MedleyDB's 122/196 and track-count presentation is consistent with the official site, while artist count is unknown and was not invented.

### stage14_rights_comparison_matrix.md

- **Complete:** metadata, individual recordings, dataset access, download, processing, ML training, embeddings, sharing, model distribution and commercial use are separated.
- **Accurate:** it does not treat archive availability or a public download as permission.
- **Accurate:** MTG-Jamendo metadata is separated from individual audio rights.
- **Accurate:** MedleyDB and MTG-Jamendo NC/NC-SA terms are not described as commercially cleared.
- **Accurate:** NSynth/TinySOL/Slakh2100 CC BY rights are limited to the dataset grants and do not clear third-party encoders or all derived models.
- **Minor concern:** the row for FMA says `UNRESOLVED` until a subset is verified, which is correctly conservative. It does not claim that the current track `license` field is clearance.

### stage14_technical_feasibility_comparison.md

- **Complete:** track counts, artist/entity units, genre coverage, multi-label support, artist-disjoint evidence and quality limitations are compared.
- **Accurate:** FMA and MTG-Jamendo preserve the strongest native genre/artist direction.
- **Accurate:** NSynth, TinySOL and Slakh2100 are instrument/synthesis datasets, not artist-disjoint genre datasets.
- **Accurate:** the 230-artist MagnaTagATune figure is presented as published-source context, but mapping is explicitly not verified.
- **Gap:** GTZAN's known quality/provenance issues are stated without a primary-source link in this report. That is not a technical-count error, but it should remain an uncertainty rather than a source-backed finding.

### stage14_final_dataset_recommendation.md

- **Complete:** strategy, weighted scores, candidate rejection, unresolved permissions and deliverable paths are included.
- **Supported:** strategy B is the most defensible because FMA combines genre, artist IDs, multi-label metadata and artist-disjoint split feasibility.
- **Not overpromoted:** the report does not declare FMA eligible for audio acquisition.
- **Correction needed:** "best rights-supported candidate" should be read narrowly. No ArtistPulse genre candidate has a fully supported audio/ML/publishing rights position. NSynth/TinySOL/Slakh2100 have clearer dataset licensing but are unsuitable for the stated genre/artist task.
- **No unsafe status:** the final status is conservative and does not select `READY FOR LIMITED AUDIO PILOT`.

## 2. Source-quality assessment

| Source | Assessment |
|---|---|
| FMA repository/paper README | Strong official technical source; the MIT repository license is not an audio license. |
| FMA track metadata | Strong local technical evidence for track, artist and split fields, but it is not a complete rights clearance register. |
| GTZAN/Marsyas | Official availability source was not fully retrievable during Stage 1.4; no current track-level rights or artist registry was established. |
| MagnaTagATune original host | Host evidence was incomplete and the Stage 1.4 source set relied partly on an HTTP host/community index. Artist, clip and rights mappings are not independently verified. |
| MTG-Jamendo pinned README/docs | Strong official dataset documentation and pinned metadata; individual license mapping remains absent from acquired TSVs. |
| MusicCaps | Strong metadata-source evidence, but the HF card does not supply standalone recording rights or redistributed audio. |
| NSynth | Strong official dataset page and explicit CC BY 4.0 dataset license. |
| MedleyDB | Strong official Zenodo and dataset-site evidence; request-gated and CC BY-NC-SA 4.0, with artist-disjoint status unverified. |
| TinySOL | Strong Zenodo record and explicit CC BY 4.0. The 5-fold split is technically structured but not artist-disjoint evidence. |
| Slakh2100 | Strong Zenodo record and explicit CC BY 4.0. Audio is synthesized and duplicate-MIDI contamination is a documented quality limitation. |

Dead or weak retrieval findings:

- Stage 1.4 retrieval could not resolve the Marsyas GTZAN page at a transport level.
- The original MagnaTagATune host is HTTP and not sufficient for a rights conclusion.
- Slakh and TinySOL have strong stable Zenodo records where the Zenodo API record/HTML was retrievable.
- No source establishes that a successful download URL or public access is permission for signal processing, training, embedding retention or redistribution.

## 3. Rights-evidence assessment

The separation of rights layers is substantially complete. The key conclusions are:

- MTG-Jamendo metadata CC BY-NC-SA 4.0 does not license associated audio.
- Individual track licenses cannot be inferred from public availability or a download flag.
- FMA's mixed license field is a useful eligibility index only after exact track/source/license verification.
- Commercial use is not cleared for MTG-Jamendo or MedleyDB. CC BY-NC-SA does not permit a typical commercial project absent separate authorization.
- CC BY 4.0 datasets are not automatically a clearance for every third-party sample source, pretrained encoder, derivative model or distribution workflow.
- MusicCaps cannot support standalone audio acquisition until source audio and rights are verified.
- No dataset in this audit is cleared for all ten activity classes.

No demonstrated eligible FMA subset exists in the current evidence. Missing FMA licenses and current/per-track terms therefore remain material blockers.

## 4. Weighted-score verification

The documented 0-5 score is normalized as `score / 5 * weight`.

Example: FMA =

`(3/5*30)+(4/5*20)+(5/5*15)+(5/5*15)+(5/5*10)+(5/5*5)+(5/5*5) = 84`

| Dataset | Rights | ML | Genre | Artist | Size | Metadata | Technical | Recalculated |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FMA | 3 | 4 | 5 | 5 | 5 | 5 | 5 | 84 |
| GTZAN | 1 | 1 | 2 | 1 | 1 | 2 | 5 | 28 |
| MagnaTagATune | 1 | 2 | 4 | 1 | 4 | 3 | 4 | 44 |
| MTG-Jamendo | 1 | 2 | 5 | 5 | 5 | 5 | 5 | 64 |
| MusicCaps | 1 | 1 | 4 | 1 | 3 | 5 | 3 | 39 |
| NSynth | 5 | 5 | 1 | 5 | 5 | 5 | 5 | 88 |
| MedleyDB | 2 | 3 | 3 | 1 | 2 | 5 | 4 | 49 |
| TinySOL | 5 | 5 | 1 | 1 | 2 | 5 | 5 | 70 |
| Slakh2100 | 5 | 5 | 1 | 1 | 4 | 4 | 4 | 72 |

The score arithmetic is internally consistent. The ordering is misleading unless interpreted separately from eligibility:

- NSynth ranks highest overall because it receives maximum rights clarity and instrument-disjoint evidence, despite 1/5 genre coverage and no artist/genre direction.
- FMA ranks highest among genre/artist candidates and is genuinely the best technically reusable and most native recommendation.
- The MTG-Jamendo rights score remains low because individual audio rights are unresolved.
- No rights score of 5 is appropriate for FMA or MTG-Jamendo.

## 5. Dataset recommendation assessment

**Recommendation supported:** continue with FMA as the preferred technical selection basis only.

Before an FMA subset can be treated as eligible:

1. A per-track primary-source license record must be obtained and retained.
2. Every missing FMA license value must be excluded or independently resolved.
3. The exact source recording, license version and licensor authority must be verified.
4. Artist and track duplicate risks must be resolved.
5. Signal processing, local storage, feature/embedding retention, training, publication and commercial use must be specifically authorized or reviewed.
6. A newly formed subset must retain artist-disjoint train/validation/test feasibility.

MTG-Jamendo remains metadata-only until the separate written-permission/crosswalk process succeeds. No alternative is established as better for ArtistPulse's native task.

## 6. Protected-file integrity comparison

**BASELINE COMPARISON NOT VERIFIED**

The workspace is not a Git repository and no independent Stage 1.4 starting-baseline hash snapshot was found. Current hashes therefore document present state but do not prove unchanged content from an earlier baseline. The few manifest-embedded values are historical manifest values, not independent starting-baseline snapshots.

### Exact protected scope

FMA benchmark and split manifests:

- `data/manifests/dataset_integrity_report.json`
- `data/manifests/fma_selected_3000.csv`
- `data/manifests/fma_sgkf_folds.csv`
- `data/manifests/fma_train.csv`
- `data/manifests/fma_val.csv`
- `data/manifests/fma_test.csv`
- `data/manifests/fma_selection_summary.json`
- `data/manifests/fma_small_eda_summary.json`
- `data/manifests/fma_remote_extraction_manifest.json`
- `data/manifests/fma_poc_5_manifest.json`
- `data/manifests/fma_poc_5_integrity.csv`
- `data/manifests/fma_audio_integrity.csv`
- `data/manifests/metadata_download_manifest.json`

FMA feature datasets:

- `data/processed/fma_features.csv`
- `data/processed/fma_features_checkpoint.csv`
- `data/processed/fma_feature_attempts.jsonl`
- `data/processed/fma_pilot_100_features.csv`
- `data/processed/fma_train_features.csv`
- `data/processed/fma_val_features.csv`
- `data/processed/fma_test_features.csv`

Original model and historical evaluation artifacts:

- `models/genre_classifier.joblib`
- `models/genre_classifier_metadata.json`
- `experiments/week3_model_comparison.json/.csv`
- `experiments/week3_hyperparameter_results.json/.csv`
- `experiments/week3_final_model_selection.json`
- `experiments/week3_final_evaluation.json`
- `experiments/week3_feature_importance.csv`
- `experiments/week3_model_results.json/.csv`
- `reports/week3/baseline_results.md`
- `reports/week3/final_model_report.md`
- `reports/week3/hyperparameter_optimization.md`
- `reports/week3/model_comparison.md`
- `reports/week3/model_explainability.md`
- historical Week 3 visualizations and three supporting Week 3 sample CSV/visualization files

MTG-Jamendo protected evidence:

- `data/mtg_jamendo/metadata/acquisition_manifest.json`
- `data/mtg_jamendo/metadata/track_license_review.csv`
- `data/mtg_jamendo/metadata/raw/autotagging-train.tsv`
- `data/mtg_jamendo/metadata/raw/autotagging-test.tsv`
- `data/mtg_jamendo/metadata/raw/autotagging-validation.tsv`
- `data/mtg_jamendo/metadata/raw/raw_30s_cleantags_50artists.tsv`

Stage 1.0-1.3 report scope:

- `reports/week1/`: 12 files
- `reports/week2/`: 4 files
- `reports/week3/`: 24 files
- Exact scope is the complete recursive file set under these three directories. The aggregate hash of sorted Stage 1.0-1.3 report-directory file hashes is `fbf4f54b3902392d90a393122d1e13a22b12384fccd41ac29dd2f777edccf940` with 40 files. This aggregate is a current-state marker, not a baseline comparison.

### Key current SHA-256 hashes

| Protected file | SHA-256 |
|---|---|
| `data/manifests/dataset_integrity_report.json` | `2AF36E178EB3C686226D7801624E724B38BBF7F2132E65506987C1081BFB4ED7` |
| `data/manifests/fma_selected_3000.csv` | `AF1E3BCBE641F25B0BCA5DF04869247686A8322B2C25532A72E3DD3C91E87BD4` |
| `data/manifests/fma_sgkf_folds.csv` | `7C5FFB20AA3D9A9CDC6BF169FCE00A5D185B7D0AEED010528FE8FC1387965167` |
| `data/manifests/fma_train.csv` | `E68ACC870C48D3DE05FEC872D3B427CE93659E5A2BD04EDCBA21F8D46CE119A9` |
| `data/manifests/fma_val.csv` | `4B47D305587C3A49D913FDD86E00D47DBE057934302BA5DD0A4C8CE1B8F9D382` |
| `data/manifests/fma_test.csv` | `0542437DBA42F631FA4E67D8F9666F3E5BF0824ECACAEF47D32AE0FB2E317393` |
| `data/processed/fma_features.csv` | `060F4C61DE894FE6B33BA24B59357919FDFAA5CC781EC2717EA36E680210E394` |
| `data/processed/fma_train_features.csv` | `DBC59C93B937290967FCB6550217BEAB56C9EEA731C42243D6B84A41656F68DB` |
| `data/processed/fma_val_features.csv` | `1B0733845E42FD95AB74BEB3860C8E466783E415C0647523141CE2BF7FB2CB03` |
| `data/processed/fma_test_features.csv` | `7F29988633712B25BDAF6B9E72AB0BBDB1EC2156747B27F8C01B217CFFDEA438` |
| `models/genre_classifier.joblib` | `DB601782976D623BB5DA48404C2192D6FC6CA54E37409F0AEB91C4371B396542` |
| `models/genre_classifier_metadata.json` | `A5A6EAD6ECE55FCB202265D1F783159C7D8E5B83527962124456C9A9044F5F77` |
| `data/mtg_jamendo/metadata/acquisition_manifest.json` | `11CC4941E07F99ACFDB8C16C165423FF961D2D4F45BBE33986FFB5043B73068A` |
| `data/mtg_jamendo/metadata/track_license_review.csv` | `B335D1C1320110474724C7C60B24F6A05DBA0BC031D7DD135207DD67C60B5ECA` |
| `data/mtg_jamendo/metadata/raw/autotagging-train.tsv` | `3B6766EE0A0AEA01FA2C2C34769CB3873C0ADC04378BBA35912EDAD37077F42B` |
| `data/mtg_jamendo/metadata/raw/autotagging-test.tsv` | `C80E43416E89AFC0B2656848E9D4D6F076CA0426003D7E0148AC8CDC6254D366` |
| `data/mtg_jamendo/metadata/raw/autotagging-validation.tsv` | `B93639BC4F716148E7A41E35E9A1D73058A0B9E65C1CC723B66E9E72726072A7` |
| `data/mtg_jamendo/metadata/raw/raw_30s_cleantags_50artists.tsv` | `A30655F45F4A7B4F9DBA2D6B51D78733BE33687EAE3E8B9795E2234D54EF4E56` |

### Manifest-baseline checks that are available

The four MTG TSV current hashes exactly match the values recorded in `data/mtg_jamendo/metadata/acquisition_manifest.json` and the Stage 1.2 evidence.

The FMA feature extraction manifest records:

- selection SHA-256 `01a1330a0a123c919135487dd099bf3c9f43e78a53cd206ec6017838d57f8e87`
- successful/failed counts and split counts
- model references to existing train/validation/test feature datasets

This confirms internal manifest consistency but is not a historical before/after baseline for Stage 1.4.

Corrected path: the protected acquisition manifest is `D:\music\data\mtg_jamendo\metadata\acquisition_manifest.json`, not a file under `data/mtg_jamendo/acquisition_manifest.json`.

### Missing protected files

No protected file listed above was missing. The expected MP3, feature, model, MTG TSV and report categories are present. No additional `*.wav`, `*.flac`, `*.safetensors`, `*.bin`, `*.onnx`, `*.pt`, or `*.pth` project asset was found outside package/test dependencies.

## 7. Test results

Exact command:

```text
.\\.venv\\Scripts\\python.exe -m pytest tests/test_mtg_license_audit.py tests/test_mtg_metadata.py tests/test_mtg_metadata_eda.py tests/test_selection_and_split.py -q
```

Current result:

- Passed: 46
- Failed: 0
- Skipped: 0
- Warnings: none observed
- Runtime: 28.09 seconds

No test failure required code or data modification.

Dependency and prohibited-change verification:

- No package install or dependency-manifest modification was performed.
- Current `pyproject.toml` SHA-256: `21B2765B31A2979DD4354E0BA7ECEBB5AE8A874CEDEB5E8AA49064FB43929A02`.
- This hash is not an historical baseline comparison.
- No audio was downloaded or newly added by this audit.
- No model weights were downloaded.
- No feature or embedding output was generated by this audit.
- No existing model, feature dataset or historical evaluation result was modified.

## 8. Remaining uncertainties

- There is no independent starting-baseline snapshot for a definitive protected-file diff.
- FMA's exact per-track rights, source ownership and missing license values are unresolved.
- FMA commercial use, processing, embedding, feature-sharing and model-distribution permissions require primary evidence.
- MTG-Jamendo's track-ID crosswalk and official audio-license mapping are unresolved.
- MagnaTagATune's original host terms and clip-to-artist mapping need stronger primary-source verification.
- GTZAN lacks a current authoritative rights and artist-ID source in the Stage 1.4 evidence.
- MusicCaps source-audio rights and permitted download mechanism remain unresolved.
- NSynth/TinySOL/Slakh2100 rights are clearer but do not match the genre/artist research direction.
- MedleyDB is NC-SA and artist-disjoint split feasibility is not established.
- Third-party pretrained encoders and output artifacts remain outside all dataset-only conclusions.

## 9. Final readiness status

**CONDITIONALLY SUITABLE - WRITTEN PERMISSION REQUIRED**

Independent audit result: **supported with minor documentation corrections**.
