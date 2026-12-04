# ArtistPulse Stage 0.8 — Dataset Recommendation

**Decision status:** Research recommendation only. No acquisition, audio download, split creation, metadata change, or implementation occurred. The original FMA benchmark and all Week 1–3 artifacts remain untouched.

## Recommendation in brief

1. **Conditional primary for non-commercial research: MTG-Jamendo.** It is the strongest candidate for a fresh artist-disjoint music-audio experiment: >55k full tracks, explicit artist IDs, duration and multi-genre tags, audio archives with checksums, published genre/artist statistics, and an official split-generation script that groups by artist. Its taxonomy and licenses do not support claiming commercial clearance.
2. **Backup: FMA, after a new track-level rights and feasibility review.** It has useful artist metadata, hierarchy, and an established eight-genre FMA Small subset. Current Stage 0.7 evidence shows zero track-level rights verified and the strict text-filtered fresh pool cannot support three all-class artist-disjoint partitions.
3. **If commercial/portfolio use must be cleared now:** **no candidate is verified suitable**. Do not acquire audio for that purpose until written permission or another source with clear recording-level commercial grants is established.
4. Keep GTZAN as historical context only, MagnaTagATune as a possible separate tagging study only after rights review, and MSD for metadata-only tasks—not as primary audio inputs.

## Candidate comparison and licensing status

| Dataset | Audio / genre utility | Artist-disjoint opportunity | License status for intended use | Decision |
|---|---|---|---|---|
| **MTG-Jamendo** | 55,701 tracks >30 sec; 320 kbps MP3; 87 genre tags in published splits; multi-label uploader tags. Large and audio-rich. | Strongest: official split code groups by artist; selected tag stats range 335–1,546 artists. Must recompute after rights/label filters. | `RESTRICTED` for commercial use by repository terms; individual recording licenses vary; metadata CC BY-NC-SA 4.0. Non-commercial research still requires human review. | **Primary, conditional and research-only unless separately authorized.** |
| **FMA** | Full-length/30-sec MP3 subsets, hierarchical genres, artist IDs, broad 106k scale; FMA Small gives 8 balanced track classes. | Structurally feasible in principle using artist IDs, but current strict new candidate subset has only 70 artists and 2 Instrumental artists. | `REQUIRES_HUMAN_REVIEW`; individual audio licenses, no track-specific rights verified in the existing audit. | **Backup only after rights and class/artist feasibility are resolved.** Preserve original FMA benchmark separately. |
| **GTZAN** | 1k 30-sec examples, 10 labels, 100 tracks/genre; small and known quality faults. | No reliable artist IDs in standard package; no credible unseen-artist split. | `INSUFFICIENT_EVIDENCE`; current audio grant not verified from the unavailable official host. | Do not use as primary or for an 85% claim. |
| **MagnaTagATune** | ~25.9k short clips; useful crowd tags and source/artist metadata, but not clean single-label genres. | Artist/source groups can be reconstructed, but genre-specific group counts and official split are unknown. | `INSUFFICIENT_EVIDENCE`; City page does not state a dataset-wide audio license. | Not a suitable primary genre corpus. |
| **MSD** | Large metadata/analysis-feature collection but core dataset does not supply raw audio and lacks a standardized eight-genre label set. | Artist IDs are present, but not useful for identical audio E1/E2/E3. | `INSUFFICIENT_EVIDENCE` for audio classification; official site transport failed in this review. | Exclude from audio benchmark. |

The labels above are project evidence categories, not legal conclusions. MTG-Jamendo’s repo code license (Apache-2.0), metadata license (CC BY-NC-SA 4.0), per-track audio licenses, and the repo’s explicit non-commercial-only condition are distinct. Its README says non-commercial research/academic use only and requires prior written authorization from Jamendo for other use. FMA likewise separates CC BY 4.0 metadata from artist-chosen audio terms. See the [dataset comparison](stage08_dataset_comparison.md) for primary URLs and detailed sources.

## Proposed target experiment

### Candidate target labels

If MTG-Jamendo is approved for non-commercial research, start with the exact source genre tags:

`electronic`, `rock`, `pop`, `experimental`, `classical`, `jazz`, `folk`, `hiphop`.

The pinned published genre statistics show 2,371–16,480 tagged tracks and 335–1,546 distinct artists per tag before eligibility filtering. These are overlapping multi-label counts. This eight-tag set is not the historical FMA taxonomy: “classical” and “jazz” replace “instrumental” and “international”; retain the new names and report a separate experiment.

**Preferred initial formulation:** eight-label multi-label genre tagging, which respects how MTG-Jamendo provides multiple tags for one recording. Use per-label precision/recall/F1, macro and micro F1, and label-wise support; do not report ordinary single-label accuracy as though tags were exclusive.

If the project insists on single-label eight-class classification, require exactly one of the selected target tags per recording (or an independently reviewed primary genre). Recompute all track and distinct-artist counts after this restriction; proceed only if each label meets the minimums below. Do not create a hand-written precedence rule to force exclusivity.

### Artist-level design and release controls

- Aim for at least **200 eligible distinct artists per class overall**; **100/class is a hard planning floor**, not a power guarantee. With 60/20/20, 100 gives about 60/20/20 artist groups, while 200 gives 120/40/40.
- Use deterministic artist-group assignment with seed 42 and stable artist-ID sorting/tie-breaking. All tracks from an artist—including tracks with several labels—stay in a single role.
- Keep train, validation and final-evaluation artists pairwise disjoint; report track and artist counts by class and role. Freeze final artists and labels before model selection.
- Pin the MTG-Jamendo repository commit `cafd8e20c265ed84f1e61f1c875327971f43a62f` (or an explicitly approved immutable release), source metadata file hashes, and each audio archive/file checksum during authorized acquisition.
- Record per-track source URL, license/version, attribution, rights-review status, audio format/duration, extraction status, duplicate checks and exclusion reason. Exclude unknown rights or decode failures; never silently replace them.
- Do not combine MTG-Jamendo and FMA tracks in one primary training/evaluation pool. Different uploader taxonomies, source populations, production styles and licenses create domain and label confounds. If cross-dataset testing is useful, make it a separately labeled domain-generalization experiment with an explicit mapping and no leakage.

### Feature/model comparison and metric safeguards

Preserve the historical FMA experiment unchanged. On the new dataset, E1 (75 handcrafted features), E2 (approved frozen embedding) and E3 (concatenation) must use exactly the same eligible track IDs and artist partitions. Use only train-fitted scaling; select by validation macro F1; report accuracy only where the task is truly single-label, plus macro/per-class F1, label supports, and artist-clustered uncertainty. Evaluate a locked test set once. The historical 44.29% FMA test score is not directly comparable because it uses different tracks, labels, source domain and historical split.

## 85% target

MTG-Jamendo provides much greater sample and artist counts than GTZAN, and its published artist-aware splitting method reduces artist leakage. Those facts improve experimental opportunity, not expected accuracy. Uploader-supplied, overlapping tags; broad genre boundaries; label noise; indie/free-music source-domain bias; class imbalance; and unseen-artist shift all remain. Filtering to single-label tracks could improve apparent separability while narrowing the task. Therefore 85% is still an ambitious, uncertain stretch goal—not a dataset promise or a selection criterion. Prioritize valid artist holdout, macro/per-class performance, calibration/error analysis and reproducibility.

## Verified facts

**Verified:** MTG-Jamendo has the official sizes/audio specification and per-tag counts cited in the comparison report; its pinned split code explicitly groups by artist. FMA licenses vary by track and local Stage 0.7 found zero track-level verified potentially suitable entries. GTZAN quality concerns are documented in the cited primary analysis. MagnaTagATune metadata includes source artist and segment fields; its host page did not state a dataset-wide audio license. MSD does not provide core raw audio.

## Primary sources

- **MTG-Jamendo:** [pinned README](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/README.md), [genre statistics](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/stats/raw_30s_cleantags_50artists/genre.tsv), [artist split code](https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/scripts/data_split.py), and [Zenodo v1 record](https://doi.org/10.5281/zenodo.3826813).
- **FMA:** [official repository/paper](https://github.com/mdeff/fma), plus the local [Stage 0.7 license decision](stage07_fma_license_decision.md) and [fresh-dataset eligibility report](stage07_fresh_dataset_eligibility.md).
- **GTZAN:** [original paper](https://doi.org/10.1109/TSA.2002.800560) and [dataset-quality analysis](https://arxiv.org/abs/1306.1461).
- **MagnaTagATune:** [official hosting page](https://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset) and [original paper](https://ismir2009.ismir.net/proceedings/OS5-5.pdf).
- **MSD:** [official site](https://millionsongdataset.com/) and [ISMIR 2011 paper](https://ismir2011.ismir.net/papers/OS6-1.pdf); the official site could not be retrieved during review.

## Assumptions

Jamendo’s written non-commercial dataset condition governs use unless Jamendo confirms otherwise. The selected eight genre tags are a proposal; they are not yet a clean, exclusive class set. The artist thresholds are project criteria, not statistical guarantees.

## Unresolved questions

Individual rights verification and whether portfolio presentation is permitted; exact eligible MTG counts after licensing/tag rules; current audio archive availability/checksums; exact sample rates and decoding behavior; and whether strict single-label filtering leaves the minimum artist counts. GTZAN’s official host and MSD’s official site could not be retrieved during this research pass.

## Dataset limitations

No candidate has verified commercial clearance. MTG-Jamendo offers the best artist-split and genre-statistics evidence but is explicitly non-commercial absent written authorization and has uploader-supplied overlapping tags. FMA has a well-defined hierarchy but unresolved per-track rights and an inadequate strict fresh pool. GTZAN lacks usable canonical artist groups and has quality faults; MagnaTagATune lacks a clear genre/license basis; MSD lacks audio. No additional candidate was promoted because the evidence reviewed did not establish a meaningful improvement over these options under the required audio, artist and rights criteria.

## Final recommendation and stop

Proceed only to a **metadata-and-rights feasibility review** of MTG-Jamendo after explicit approval—not to audio acquisition. If Jamendo commercial authorization is unavailable and commercial compatibility is mandatory, pause selection and seek an opt-in/commissioned catalog with explicit commercial audio grants. Keep FMA as a distinct, track-reviewed fallback and preserve its historical benchmark. No dataset download, manifest, split, training or feature work is authorized in Stage 0.8.
