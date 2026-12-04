# ArtistPulse Stage 0.7 — Final Readiness Decision

**Decision date:** 2026-11-29  
**Verdict: `NOT READY`**

## Basis

### Verified facts

- **Model:** Revision-pinned review supports CLAP as a conditional primary and AST as a fallback based on declared licenses and native Transformers support. Neither is cleared for use. CLAP's Apache-2.0 model declaration does not establish rights for its training data or FMA audio. MERT declares CC BY-NC 4.0, requires custom remote code and has a Transformers-version warning. BEATs checkpoint provenance/license could not be pinned. See [model decision](stage07_model_decision.md).
- **FMA rights:** Original 3,000-track selection has 3,000 non-empty but source-unverified labels; fresh 4,343 candidates have 4,338 non-empty source-unverified labels and five missing labels. Track-specific verified potentially suitable count is **zero** for both. See [license decision](stage07_fma_license_decision.md).
- **Fresh set:** 4,343 unseen-artist metadata candidates / 481 artists; strict BY-or-CC0 text screen gives 641 / 70 artists, all still unverified. Only two Instrumental artists remain in that strict pool, so it cannot support three artist-disjoint roles with all eight genres. Candidate MP3s are not local and extraction status is unknown. See [dataset eligibility](stage07_fresh_dataset_eligibility.md).
- **GPU:** RTX 3050 Laptop GPU, 6 GiB VRAM, driver 610.62 and Python 3.12.10 are present. PyTorch and Transformers are absent, so CUDA availability and model inference are untested. CUDA is plausible, not verified. See [environment readiness](stage07_environment_readiness.md).
- **Pilot:** Proposed 64-track gate is measurable; for 6,274 tracks a 24-hour limit permits 13.77 seconds per track inclusive of one-time setup. No pilot data exists. See [pilot protocol](stage07_pilot_protocol.md).
- **Original benchmark:** Preserve Week 1–3 manifests, audio, feature data and reports unchanged. Historical scores remain historical. The [Week 3 baseline report](../week3/baseline_results.md) records Logistic Regression validation accuracy 44.76% and macro F1 0.4370; the [85% feasibility assessment](85_percent_feasibility_assessment.md) records the historical SVM test accuracy as 44.29% and macro F1 0.4337. The test score must not be used for future model selection. No legal conclusion about prior or continued processing is made.

### Evidence-backed conclusions

1. A defensible fresh eight-class artist-disjoint evaluation cannot be frozen from current evidence. License status and candidate audio success are unresolved; the strict text filter also leaves too few Instrumental artists for three-way separation.
2. A technically plausible GPU/runtime combination is not a verified working environment. No claim that CUDA or inference is supported is justified before the approved smoke test and 64-track pilot.
3. Continue to preserve historical results as clearly labeled historical academic experiments, subject to human/legal advice. Do not redistribute raw FMA audio or represent historical retention as license clearance.
4. Keep 85% accuracy as an ambitious stretch target, not a forecast or promise. Existing development evidence around 45–51%, broad/overlapping genre labels, artist-disjoint evaluation, sample size and potential label noise provide no evidence that 85% is likely. Use accuracy alongside macro F1, per-class F1, artist-aware uncertainty and reproducibility. A meaningful improvement should be predeclared, measured on the same eligible tracks/partitions for E1/E2/E3, and consistent across classes—not merely a higher accuracy on a different set.
5. The old 44.29% historical test score is not directly comparable to a score on a new artist cohort: distributions, artists and sampling differ. Keep that old test score distinct; evaluate a frozen historical classifier only once on a newly approved final set using matching 75-feature inputs, never for tuning.

## Preserved hybrid experiment protocol

After the blockers are resolved, compare all three representations on the exact same rights-eligible tracks, successful audio intersection, and artist-disjoint train/validation/final partitions:

- **E1:** the unchanged 75 handcrafted features. Reproduce the established Week 2 preprocessing for new tracks; do not rewrite historical feature artifacts.
- **E2:** frozen embeddings from the approved, revision-pinned model: conditional primary CLAP (512-dimensional audio projection), or AST fallback (768-dimensional hidden representation).
- **E3:** concatenate E1 and E2 (587 dimensions with CLAP, 843 with AST). Scale E1 and E2 independently using transforms fit on training data only; default to equal block weighting. Any block-weight search must be bounded and use validation only.

Use the Stage 0.6 bounded model families/search ranges (Logistic Regression, linear and RBF SVM; Random Forest for E1/E3 only), fitting preprocessing inside training-only pipelines. Select by validation macro F1. Report accuracy, macro precision, macro recall, macro F1, weighted F1, per-class F1/support and confusion matrices. Log attempted/successful/failed tracks by split and genre; do not impute or silently replace failures. E1/E2/E3 results must use their identical successful-track intersection. Report model/setup, preprocessing and inference times separately, plus end-to-end time, process RAM and GPU VRAM. Use artist-clustered uncertainty for paired comparisons.

Freeze model revisions, processing, partitions and analysis before opening the new final evaluation. Evaluate the selected new pipeline on that final set once, with no tuning or selection on final labels. Separately score the frozen original 75-feature classifier on matching E1 inputs from the new final set; do not retrain it. Keep this reference distinct from the original 44.29% historical test result. Never use either locked final test set for model selection.

## Required corrections before Stage 1

1. Obtain human/legal review and track-specific authoritative rights evidence for all intended audio; choose a documented intended-use policy. Do not infer clearance from license text.
2. Establish a source-verified fresh dataset large and balanced enough for the planned classes and artist-disjoint train/validation/final roles. If FMA cannot provide that, choose a rights-documented alternative or narrow the claim.
3. Verify extraction success for every proposed candidate before freezing any manifest, then calculate exact genre/artist counts and run the assertions in [stage07_fresh_dataset_eligibility.md](stage07_fresh_dataset_eligibility.md). Keep final-evaluation artists locked.
4. After approval, validate an isolated Python/PyTorch/CUDA environment and complete the predeclared 64-track pilot. Do not begin embeddings before rights and data feasibility are resolved.
5. Approve the paired E1/E2/E3 protocol above, including the bounded search, metrics and resource/runtime gates; preserve the historical classifier comparison as a separate frozen reference.

## Assumptions

- The 6,274-track total remains an estimate, not the current eligible candidate count.
- License-text screens are planning filters only; applicability of NC/ND/SA conditions to internal extraction and derivatives requires human/legal analysis.
- The conditional CLAP/AST representations and dimensions are protocol candidates, not validated feature outputs.

## Unresolved questions

- Can track-level rights be verified and a sufficiently broad alternative dataset be found if FMA eligibility is inadequate?
- Will peak VRAM/RAM, CPU/GPU throughput, output reproducibility and package interoperability satisfy the pilot gates?

## Scope and stop

Only the six requested Stage 0.7 reports are deliverables. No model or audio downloads, package changes, feature/embedding extraction, inference, training, new manifests, or Week 1–3 modifications were performed. **Do not begin Stage 1. Stop here and wait for explicit approval.**

Evidence links and local artifacts are cited in the six reports and the linked Stage 0.6 reports.
