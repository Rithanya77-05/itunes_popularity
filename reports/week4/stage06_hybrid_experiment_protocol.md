# ArtistPulse Stage 0.6 — Hybrid Experiment Protocol

This protocol preserves the Week 1–3 benchmark and uses only new versioned Week 4 outputs. It is not authorization to start Stage 1. Fresh tracks, including pilot tracks, require individual rights clearance first.

## Dataset and representations

Use the provisional reassessment in [stage06_fresh_dataset_reassessment.md](./stage06_fresh_dataset_reassessment.md): 2,567 successful original train + validation rows, plus 1,646 fresh training rows; new validation 416; locked fresh final evaluation 418. These values assume the conditional non-commercial/no-ND metadata screen and are not cleared counts. Do not load historical test data. The old validation data was used in Week 3 development; it may be included in new training, but it is not a fresh validation estimate.

All representations must use exactly the same eligible track IDs, artists, and train/validation/final-evaluation roles:

- **E1:** the existing 75 numerical handcrafted features. For new tracks, reproduce the Week 2 mono/22,050 Hz/peak-normalized extraction exactly, in versioned paths; do not alter original CSVs.
- **E2:** selected frozen pretrained vectors. Primary candidate MERT-v1-95M at revision `12af15fef9d0ac838c3f475bfbbf26d2060dd4f5` gives a planned 768-dimensional vector per track: six sequential five-second windows, last hidden-layer time mean, then window mean. AST fallback also provides a 768-dimensional hidden representation; use three sequential 10-second windows as an explicit planned policy, noting the pinned AST metadata specifies 16 kHz and 1,024 max mel frames but not a separately validated duration. CLAP has a 512-dimensional projection and 10-second/48 kHz processor; use three sequential 10-second windows if selected.
- **E3:** concatenate the same E1 and E2 rows: 843 dimensions for MERT/AST, or 587 for CLAP. Scale each block using training-only fitted transforms. Start with equal block weighting; if tested, predeclare `{0.5, 1.0, 2.0}` block multipliers and select only on new validation.

## Preprocessing and controlled model search

Fit all transforms within sklearn Pipelines on the training partition only. Standardize E1 and E2 independently for E3; do not fit scalers/PCA using validation or evaluation data. Do not use IDs, artist/album/title, paths, or license metadata as features. Start without PCA.

Bounded comparison:

| Family | Configurations |
|---|---|
| Logistic Regression | `StandardScaler`; `lbfgs`; `max_iter=2000`; `C in {0.1, 1, 10}`; `class_weight=None` initially |
| Linear SVM | `StandardScaler`; `C in {0.1, 1, 10}`; `class_weight=None` initially |
| RBF SVM | `StandardScaler`; `C in {1, 10}`; `gamma in {"scale", 0.01}`; `class_weight=None` initially |
| Random Forest | E1 and E3 only; `n_estimators=300`; `max_depth in {None, 20}`; `min_samples_leaf in {1, 2}`; fixed seed |

Do not add gradient boosting, a neural network, or a broad search in this phase. Keep the unweighted model as the primary baseline. If training/validation class counts or errors justify it, compare `class_weight="balanced"` only within the predeclared validation search; no resampling or augmentation of validation/evaluation data.

## Selection, failures, metrics, and final evaluation

- Select using **validation macro F1**. Report accuracy, macro precision, macro recall, macro F1, weighted F1, and per-class F1/support; include confusion matrices and per-track predictions for paired analysis.
- Keep failures explicit. Report counts intended, attempted, successful, and failed by split and genre. Do not impute failed audio or replace tracks. For fair E1/E2/E3 comparison, use the same successful intersection and state its size; keep the original attempt record.
- Measure model load, audio decode/resample/window preparation, inference, and write time separately. Record end-to-end wall time, seconds/track and seconds/window, process peak RAM, GPU peak VRAM, and device/software versions after warm-up.
- Use identical validation tracks for paired error analysis. Estimate metric differences with an artist-clustered bootstrap; tracks by one artist are not independent.
- After configuration, transform pipeline, track manifest, revisions, and hashes are frozen, refit the selected new pipeline on the predeclared training plus new validation data, then evaluate the locked fresh final set once. Do not tune, select, or threshold on final labels.
- Separately score the **frozen original saved 75-feature classifier** on the exact new final-evaluation E1 inputs. Do not retrain it or use the historical test. Report this as a same-new-evaluation baseline, separate from the historical 44.29% / 0.4337 score. Predeclare the models and outputs before unlocking the new final set.

## Pilot and resource stop gate

The 64-track pilot remains eight tracks per genre, drawn only from rights-cleared development artists and never from final-evaluation artists. Record model load/setup time; audio preprocessing; per-track and per-window inference; output shape; success/failure counts; peak RAM/VRAM; NaN/Inf checks; and repeated-output reproducibility. If CPU and GPU are both feasible, run the same 64 inputs on each device and report timings separately; compare values within a predeclared numeric tolerance.

For the original 6,274-track planning workload, the 24-hour gate is:

```text
T_projected = T_setup_and_model_load + 6,274 * measured_mean_end_to_end_seconds_per_track
pass only if T_projected <= 86,400 seconds
```

That is at most **13.77 seconds per track averaged across the whole run, with model loading and setup included**. Measure setup separately, but include it once in the projected wall time. The corrected provisional metadata screen would plan 5,047 rows (24-hour average 17.12 seconds/row), before any rights/audio exclusions; recompute the gate from the final approved row count. If the chosen device exceeds 24 hours, hits OOM, or yields invalid/non-reproducible outputs, stop and recommend the GPU/CPU alternative or AST. Do not silently shrink the track set or change windows.

No model was loaded, no extraction ran, and no historical test data was accessed for Stage 0.6.
