# Stage 1.1 — Experimental Protocol Recommendation

**Status:** Metadata-only experiment design. No model was trained or evaluated; no audio was acquired or processed.

## Recommended cohort and partition use

Use **Design A** from the [dataset design comparison](stage11_multilabel_design_comparison.md): all metadata tracks carrying at least one of the eight selected genre tags, preserving each track’s set of labels. Keep the official MTG-Jamendo split-0 train, validation, and test assignments unchanged. The source artist IDs are disjoint across these partitions, but this is not real-world identity resolution. Never use artist IDs as model input features.

Use train for parameter fitting, validation for all model/feature/threshold choices, and test once for final reporting. Do not tune, select thresholds, or choose a model based on test labels. If track-level licensing later excludes audio, first produce a rights-reviewed retained cohort and report how those exclusions change label and artist support; do not silently substitute tracks or move artists between splits.

## Multi-label metric set

Report metrics from the same held-out predictions and disclose the decision threshold policy:

1. **Per-label precision, recall, and F1**, with positive support and distinct artist support for each label.
2. **Macro precision/recall/F1** across labels, giving each genre equal weight and exposing weak rare-label performance.
3. **Micro precision/recall/F1**, aggregating all label decisions and reflecting overall label-instance performance.
4. **Hamming loss**, the fraction of incorrect label decisions across the track-label matrix.
5. **Subset accuracy / exact match**, the fraction of tracks for which the entire predicted label set is correct. Include it as a strict supplementary metric, not as the sole score.
6. **Average precision per label and macro mean average precision (mAP)** from continuous scores; provide per-label AP and positive support because macro AP can be unstable for scarce labels.
7. **Per-label precision-recall curves**, which show the precision/recall trade-off under label imbalance. Report the curve/AUPRC convention and positive prevalence baseline.

Ordinary eight-class accuracy is not appropriate for the recommended task: a track may have multiple true labels, so converting it to one class discards ground truth, while exact-set correctness is a different and much stricter quantity. Do not compare multi-label metrics directly to the historical FMA single-label accuracy as though they measured the same task.

## Threshold selection without test leakage

- Keep scores continuous for AP/mAP and precision-recall curves.
- On validation only, choose either a fixed common threshold or per-label thresholds using a declared objective (for example per-label F1, with a predeclared tie rule). Document the threshold search grid and positive support.
- Freeze the selected thresholds and all model choices before opening test labels. Apply them once to test for thresholded precision/recall/F1, micro/macro F1, Hamming loss, and exact match.
- Include a fixed-threshold reference when useful, and report test AP from scores without tuning on test. Do not choose thresholds separately on test or optimize test macro-F1.
- If validation support for a rare label is too small for stable threshold selection, state this limitation and prefer a common predeclared threshold or report threshold sensitivity on validation rather than claiming a precise optimum.

## Split support and uncertainty

All eight labels occur in train, validation, and test, and the official partitions have no source `ARTIST_ID` overlap. However, tracks from one artist are clustered, the label distributions are imbalanced, and multi-label combinations can be rare. Publish split-level positive tracks and distinct artists, per-label metrics, cardinality, and the number of examples in each reported combination. Avoid interpreting tiny pair/combo estimates as precise. If uncertainty intervals are later added, resample at artist level within the test partition rather than treating tracks as independent; preserve test partition membership and document the procedure.

## Audio and rights gate

These metadata counts estimate possible candidate cohort sizes only. They do not prove audio availability, readability, or rights eligibility. Before any audio stage, review the license of every selected recording, account for the dataset’s non-commercial research restriction and attribution obligations, record exclusions, and obtain explicit approval. Do not infer permission for public distribution of audio, embeddings, features, or trained weights from metadata acquisition.

## Reproducibility and unresolved questions

The analysis is reproducible from the pinned commit and four manifest-verified TSVs; deterministic sorting and fixed category ordering are used in tables and plots. Figures use Matplotlib’s non-interactive backend and default color cycle, with no seaborn. Focused test results recorded for this stage: **13 passed in 10.39s**. The report and figures are generated by `scripts/analyze_mtg_jamendo_metadata.py`.

Remaining questions before audio experimentation: track-level licenses and rights-cleared counts; any alias/duplicate identity relationships not represented by source artist IDs; and whether the intended public/portfolio use satisfies the dataset’s non-commercial terms. None is resolved by this EDA.
