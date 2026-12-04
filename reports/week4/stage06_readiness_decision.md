# ArtistPulse Stage 0.6 — Readiness Decision

**Decision: NOT READY**

The Stage 0.5 factual issues have been investigated and the planning documents updated, but Stage 1 must not begin. The required per-track rights clearance is incomplete, the model runtime is not installed or tested, the proposed dataset has not been frozen, and no pilot has established real throughput or memory use.

## Resolved findings

- The machine is not physically CPU-only: `nvidia-smi` sees an RTX 3050 Laptop GPU with 6 GiB VRAM, driver 610.62, CUDA UMD 13.3. PyTorch is absent, so CUDA execution is unverified.
- PyTorch's current Windows CUDA wheel family supports Python 3.12; NVIDIA driver compatibility is plausible for the current cu132 wheel. MERT's required Transformers 4.38 compatibility with a compatible PyTorch release remains untested.
- Exact Hub revisions, card license metadata, preprocessor/config details, weight sizes, and constraints for MERT, AST, and CLAP are recorded in [stage06_model_license_comparison.md](./stage06_model_license_comparison.md).
- The full initial selection includes 3,000 rows and 1,828 artists. License labels are present for all original rows, but none has track-specific rights-page verification. Five fresh candidates have missing labels; other candidates include ND/NC/SA terms, Public Domain Mark, and Art Libre labels requiring review.
- Applying a conservative metadata screen gives a 2,977-track review queue and a 2,480-track capped split simulation, not a legally usable dataset. The resulting role sizes are 1,646 fresh training / 416 validation / 418 final evaluation; all split assertions passed in-memory. No manifest was written or frozen.
- The Stage 0.6 license inventory proposal is [stage06_fma_license_review_proposal.csv](./stage06_fma_license_review_proposal.csv). It records 7,343 distinct rows across the original selection and preliminary fresh pool, exact metadata labels and restrictions, metadata archive provenance, and blank per-track evidence URLs. It is a review queue, not a benchmark manifest.

## Required gates before Stage 1

1. **Define intended use and distribution:** confirm whether all research is non-commercial and whether audio, features, embeddings, checkpoints, or trained models may leave the project. This changes treatment of NC, ND, SA, attribution, and model licenses.
2. **Human/legal track review:** resolve each selected track's authoritative rights page, exact license/version, holder, use conditions, attribution, and redistribution restrictions; record reviewer/date/evidence. Review MERT's CC BY-NC terms and the checkpoint/training-data provenance for whichever model is selected. No “non-empty field” counts as clearance.
3. **Rebuild the candidate pool after clearance:** exclude all artists from all 3,000 initial original tracks, missing/ambiguous/incompatible licenses, and invalid audio. Do not assume the provisional counts survive. Create and review manifests only after approval.
4. **Validate the isolated inference environment:** leave `D:\music\.venv` intact; select exact mutually compatible Python/PyTorch/Transformers/torchaudio versions; pin model revision and audit remote code; then demonstrate GPU availability or explicitly choose CPU.
5. **Run the rights-cleared 64-track pilot only after approval:** measure load/preprocessing/inference time and peak RAM/VRAM; verify outputs and reproducibility. Apply the 24-hour projection gate, including setup/model load. If it fails, stop and propose another model/device without reducing the set.
6. **Freeze evaluation protocol:** preserve Week 1–3 artifacts and the historical test. Freeze artist-disjoint split IDs, schemas, model search, final-evaluation lock, and the same-new-evaluation frozen historical-model comparison before training.

The conservative fresh-data scenario assumes non-commercial internal research and no source-audio redistribution. If that assumption is not confirmed, the corresponding candidate counts are not applicable. Public Domain/CC0 labels are also not rights-page verification. Retaining Week 1–3 model/report artifacts as internal historical records is an archival recommendation only, not a legal conclusion.

## 85% stretch target

The supplied historical benchmark (50.58% validation accuracy, 44.29% historical-test accuracy, historical-test macro F1 0.4337) does not support a claim that 85% is currently likely. It is an ambitious stretch target, not a forecast or acceptance threshold. Eight-class FMA labels can be acoustically overlapping, and the original sample is small; expanded, artist-disjoint data and music-specific representations could improve generalization, but no Stage 0.6 experiment measures that improvement yet. The Week 1–3 historical test has already influenced prior development and is not independent evidence for a new model. Its score cannot be directly compared as if it were the same evaluation population as the proposed fresh artist-disjoint set.

A scientifically meaningful improvement should be predeclared on the locked fresh evaluation set, emphasize macro F1 and per-class performance alongside accuracy, and include uncertainty estimates clustered by artist. Compare representations on the same tracks and splits, and report errors and resource cost. Do not select solely on accuracy: a higher aggregate accuracy can hide regressions on minority genres, while class balance and artist composition differ between evaluation sets. The historical metrics and target are recorded in [85_percent_feasibility_assessment.md](./85_percent_feasibility_assessment.md).

## Scope and next action

Created only six Stage 0.6 reports and the explicitly labeled license-review proposal CSV under `reports/week4/`. Did not install packages, download model weights/audio, extract embeddings, train models, create benchmark manifests, change existing datasets, or modify Week 1–3 artifacts. The prior 65-pass test result was not rerun because this was a documentation/research task.

**Stop here. Await explicit approval** of the intended-use/licensing review process and any subsequent Stage 1 work.
