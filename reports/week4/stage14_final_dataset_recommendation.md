# Stage 1.4 - Final Dataset Recommendation

**Decision date:** 2026-11-30
**Status category:** Selection and rights readiness

## 1. Number of datasets investigated

Nine: FMA, GTZAN, MagnaTagATune, MTG-Jamendo, MusicCaps, NSynth, MedleyDB, TinySOL and Slakh2100.

## 2. Primary sources reviewed

- FMA official repository and license
- Marsyas/MagnaTagATune-era public sources and the MagnaTagATune research index
- Pinned MTG-Jamendo repository, README and official docs
- MusicCaps Hugging Face card and MusicLM arXiv paper
- NSynth official Magenta page
- MedleyDB official site and Zenodo
- TinySOL Zenodo record
- Slakh2100 Zenodo record
- CC 4.0 legal codes

## 3. Rights comparison

No candidate can be declared fully cleared for ArtistPulse's complete audio/ML/publishing workflow.

MTG-Jamendo is safe only as metadata work. FMA remains mixed-license and requires a newly verified eligible subset. GTZAN and MagnaTagATune lack adequate current rights evidence. MusicCaps is YouTube-ID metadata rather than a rights-cleared downloadable audio corpus. NSynth, TinySOL and Slakh2100 have clear CC BY 4.0 dataset terms but do not fit the native genre/artist task. MedleyDB is NC-SA and request-gated.

## 4. Technical comparison

FMA is the best technically suitable genre candidate. MTG-Jamendo is a close native fit but cannot be used for audio yet. MagnaTagATune is technically useful for tagging. NSynth/TinySOL/Slakh2100 are highly practical instrument/synthesis benchmarks, not genre/artist benchmarks. MusicCaps is rich but indirect. GTZAN is too small and artist-disjoint feasibility is unknown.

## 5. Weighted scores

Weights: audio rights 30%; ML permission 20%; genre 15%; artist-disjoint 15%; size/diversity 10%; metadata 5%; technical practicality 5%.

Scores use 0-5, with evidence-based rationale. N/A is not used for total rights scores because a candidate with unresolved public rights is scored low rather than artificially high.

| Candidate | Rights | ML | Genre | Artist disjoint | Size/diversity | Metadata | Technical | Weighted /100 | Evidence |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| FMA | 3 | 4 | 5 | 5 | 5 | 5 | 5 | 84 | Mixed track licenses but official track license field; strong artist/genre metadata |
| GTZAN | 1 | 1 | 2 | 1 | 1 | 2 | 5 | 28 | Public archive only; no verified track rights or artist ID |
| MagnaTagATune | 1 | 2 | 4 | 1 | 4 | 3 | 4 | 44 | Host archive; rights/artist mapping unresolved |
| MTG-Jamendo | 1 | 2 | 5 | 5 | 5 | 5 | 5 | 64 | NC academic terms, mixed audio rights, 0 eligible tracks |
| MusicCaps | 1 | 1 | 4 | 1 | 3 | 5 | 3 | 39 | YouTube ID metadata; source audio/artist rights unresolved |
| NSynth | 5 | 5 | 1 | 5 | 5 | 5 | 5 | 88 | CC BY 4.0 and instrument-disjoint official split; not genre/artist native |
| MedleyDB | 2 | 3 | 3 | 1 | 2 | 5 | 4 | 49 | CC BY-NC-SA 4.0, request-gated; artist-disjoint unknown |
| TinySOL | 5 | 5 | 1 | 1 | 2 | 5 | 5 | 70 | CC BY 4.0; 14 instruments, no artist disjoint |
| Slakh2100 | 5 | 5 | 1 | 1 | 4 | 4 | 4 | 72 | CC BY 4.0; synthesized, duplicate-MIDI risk, no artist unit |

ML permission scores do not imply specific embedding, model-distribution or commercial clearance. Those activities remain separate.

## 6. Artist-disjoint feasibility

FMA and MTG-Jamendo have the strongest documented artist-disjoint direction. FMA has official and SGKF splits with no artist overlap. MTG-Jamendo also has artist-disjoint metadata splits, but 0 verified eligible audio tracks. MagnaTagATune has a published 230-artist number but no locally verified clip/artist mapping. Others provide instrument or track units rather than artists.

## 7. Multi-label suitability

FMA is strongly multi-label in genre/tags and MTG-Jamendo preserves the native local label-rich direction. MagnaTagATune is also strongly multi-label but rights and artist evidence are weaker. MusicCaps is rich in aspects but not a direct audio archive. Instrument datasets are not comparable native genre multi-label benchmarks.

## 8. Best technical candidate

**FMA**, subject to an exact rights-filtered eligible subset.

## 9. Best rights-supported candidate

No rights-supported ArtistPulse genre candidate is fully established. Among the technically practical alternatives, **TinySOL and NSynth** have clear CC BY 4.0 dataset licensing, and Slakh2100 also has CC BY 4.0, but all are instrument-note/synthesis datasets rather than artist-disjoint genre corpora. FMA has the clearest path for ArtistPulse but not yet an individually verified eligible subset.

## 10. Recommended strategy

Choose **B. Reuse FMA only through a newly verified eligible track subset.**

Reason: FMA preserves the project’s genre, artist, multi-label, and artist-disjoint direction better than the alternatives. Its official metadata already contains track and artist identifiers and track license fields, so a defensible individual verification workflow is possible. It must not proceed wholesale and no eligible subset exists now.

Rejected candidates:
- GTZAN: rights and artist IDs infeasible to verify.
- MagnaTagATune: rights and clip/artist mapping unresolved.
- MTG-Jamendo: metadata-native but zero verified eligible audio.
- MusicCaps: YouTube-derived and rights-unknown.
- NSynth/TinySOL/Slakh2100: wrong task for ArtistPulse genre/artist generalization.
- MedleyDB: small, request-gated, NC-SA and artist-disjoint feasibility unknown.

## 11. Unresolved permissions

- FMA: exact track license, missing licenses, source/artist rights, processing, embeddings and model/feature distribution.
- MTG-Jamendo: official track-license crosswalk, track URLs, API terms, exact individual licenses and every downstream ML activity.
- All datasets: pretrained-encoder rights and trained-model publication rights remain independent of dataset terms.
- Commercial deployment remains unresolved unless separately authorized.

## 12. Four report paths

1. [Candidate research](/D:/music/reports/week4/stage14_dataset_candidate_research.md)
2. [Rights comparison matrix](/D:/music/reports/week4/stage14_rights_comparison_matrix.md)
3. [Technical feasibility comparison](/D:/music/reports/week4/stage14_technical_feasibility_comparison.md)
4. [Final recommendation](/D:/music/reports/week4/stage14_final_dataset_recommendation.md)

## 13. Test results

The relevant existing suite passed: **46 tests passed in 25.63 seconds**.

Tests run:
- test_mtg_license_audit.py
- test_mtg_metadata.py
- test_mtg_metadata_eda.py
- test_selection_and_split.py

No test or package installation changed project files.

## 14. Integrity verification

The Stage 1.4 review did not modify protected evidence.

At completion, SHA-256 verification was recorded for:
- FMA dataset integrity, selected-3000, SGKF folds and metadata download manifests
- MTG-Jamendo acquisition manifest, track-license register and all four acquired metadata TSVs

Existing report inventories show the Stage 1.0–1.3 report set remains present. No git repository/baseline commit is available in this workspace, so no git diff-based baseline comparison could be performed. There is no evidence of a prior Stage 1.4 report set; all four reports were added now.

Observed integrity findings:
- Original FMA benchmark files: not modified during this stage
- FMA manifests: not modified
- MTG-Jamendo metadata TSVs: unchanged; known acquisition SHA-256 values were reobserved
- Acquisition manifest: unchanged
- Track-license register: unchanged
- Stage 1.0–1.3 reports: unchanged
- No audio or model assets downloaded
- No dependencies installed
- No benchmark data, metadata splits or license register modified

## 15. Final readiness status

# CONDITIONALLY SUITABLE — WRITTEN PERMISSION REQUIRED
