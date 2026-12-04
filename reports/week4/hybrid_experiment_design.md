# ArtistPulse Stage 0 — Hybrid Experiment Design

## Goal and boundaries

Compare handcrafted, frozen pretrained, and fused representations under identical artist-disjoint data splits. Use **validation macro F1 as the primary model-selection metric**. Accuracy, macro precision/recall, weighted F1, per-class F1, confusion matrices, runtime, and memory are required secondary measurements. Do not tune against either historical test results or the new locked evaluation split.

## Proposed data protocol

Use the deterministic, metadata-only candidate/split proposal in `fresh_evaluation_dataset_proposal.md`, subject to per-track license clearance and audio validation:

- Historical model training data eligible for new training: original successful train + validation only (2,567 rows); explicitly exclude all 429 historical test rows.
- Fresh data after the proposed 20-per-artist cap: 2,477 training, 616 validation, 614 final evaluation tracks from disjoint artists.
- Estimated model-training pool: 5,044 rows. Fresh validation and evaluation labels remain inaccessible until the relevant stage; historical test is not a new experiment split.
- Use identical track IDs for E1/E2/E3 comparison. If a representation fails extraction, record it; compare models on the same successful intersection and report intended/attempted/successful counts. Do not silently discard or impute failed rows.

## Representation definitions

| Config | Input features | Shape | Rules |
|---|---|---:|---|
| **E1 — Handcrafted** | Existing 75 features for old train/validation plus newly extracted features for approved fresh tracks | 75 | Use the exact tested Week 2 definitions and preprocessing; write new outputs under `data/processed/week4_v1/`, not over Week 2 files. Remove IDs, labels, extraction status, paths, and other metadata. |
| **E2 — Pretrained** | Frozen MERT-v1-95M track vectors | 768 | Follow the separate MERT plan: mono, 24 kHz, six five-second windows, last-layer temporal mean then window mean. No supervised fine-tuning. |
| **E3 — Hybrid** | E1 concatenated with E2 | 843 raw dimensions | Scale each block using training-only fitted transforms. Normalize/weight the blocks so 768 embedding coordinates do not dominate solely by dimensionality; choose any block weight on training/validation only and record it. |

For any scaler, feature selection, dimensionality reduction, or calibration, fit only within the training pipeline. Start without PCA; if tested later, fit PCA on training rows only. Keep the metadata manifest separate from numerical matrices. Store E1/E2/E3 schemas, ordering, source IDs, split IDs, and hashes.

## Small controlled model comparison

Avoid a broad search. First compare three CPU-suitable classifiers across E1/E2/E3:

1. Logistic Regression with `StandardScaler` inside a pipeline.
2. Linear SVM with `StandardScaler` inside a pipeline.
3. RBF SVM with `StandardScaler` inside a pipeline.

Add a small, fixed Random Forest comparison on E1 and E3 only, as a nonlinear tree-based check against the Week 3 baseline. Use fixed seed and modest, recorded settings; perform at most a small validation-only adjustment if evidence requires it. Do not run a large hyperparameter sweep.

Do not include gradient boosting in the first experiment: no boosting dependency is installed, a bounded random-forest candidate already tests nonlinear tree interactions, and data/CPU budget is limited. Consider one sklearn HistGradientBoosting run only if the initial comparison identifies a concrete reason. Do not use a compact neural classifier initially: the frozen representation plus 5,044 estimated training rows does not justify introducing neural-training complexity on CPU. Revisit only if the pilot and validation evidence warrant it.

Use no class weighting at the start; the original split is nearly balanced. Reconsider class weights only if the actual fresh training distribution and validation errors support it, and select them on validation. Do not feed `track_id`, artist/album IDs, file paths, titles, or filenames into any model.

## Selection, timing, and paired error analysis

- Primary selection: highest validation macro F1; use parsimony, fit/inference time, and per-class degradation as tie-breakers. Do not use accuracy alone.
- For each model record accuracy, macro precision, macro recall, macro F1, weighted F1, per-class precision/recall/F1/support, confusion matrix, fit time, prediction time, and peak process memory.
- Keep row-wise validation predictions for all three representations. For each same validation track, count E1/E2/E3 correct/incorrect transitions and class-specific improvements/regressions. Add artist-clustered bootstrap intervals for metric differences; do not treat tracks by one artist as independent.
- Explainability on validation only: permutation importance for the selected pipeline, plus block-level contribution for E3. Importance is association/model reliance, not causation.
- Freeze model config, preprocessing, representation, feature order, and source/manifests hashes before unlocking final evaluation. Fit the selected pipeline on the approved training + validation data only if that refit rule is predeclared, then score the fresh evaluation once.

## Augmentation and expansion

Prioritize legally cleared unseen-artist FMA Small data over augmentation. Its candidate pool is large enough to add thousands of rows, but Instrumental has only 14 unseen artists and must be monitored.

- If testing augmentation later, generate variants from training audio only and keep every variant grouped with its source artist/track in the training partition.
- Small gain changes are largely canceled by the existing handcrafted peak normalization and may be normalized by the MERT processor.
- Small time shifts/crops may preserve labels but can remove genre cues; test only on training data with validation selection.
- Additive noise can change embeddings and feature estimates, especially at poor SNR; defer unless a concrete robustness use case exists.
- Avoid pitch/speed changes initially because they can alter timbre, groove, and genre cues. Never augment validation or final-evaluation audio.

## Versioned outputs and reproducibility

After approval, use new paths only: `data/manifests/week4_v1/`, `data/processed/week4_v1/`, `experiments/week4_v1/`, `models/week4_v1/`, and `logs/week4_v1/`. Preserve the source Week 1–3 files. Pin and record seed 42, feature definition revision, audio/model preprocessing, MERT immutable revision, dependency versions, and hashes for split and result files. Write progress/checkpoints atomically and retain failures.

## Evaluation tracks

**Historical benchmark:** preserve the existing 44.29% test accuracy / 0.4337 macro F1 as a fixed historical reference only. Do not re-evaluate or tune against it.

**Expanded benchmark:** fit/select using only the 5,044 estimated training rows and new 616-track validation split. Keep the proposed 614-track final evaluation split locked until the model is selected. Verify zero artist overlap among all three new roles and between all fresh roles and historical artists. Access the evaluation once, record the manifest/model/preprocessing hashes, and publish all metrics and uncertainty without subsequent changes.
