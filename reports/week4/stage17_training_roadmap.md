# ArtistPulse Stage 1.7 - Training Roadmap

**Roadmap date:** 2026-12-03

No model is trained in this stage.

## Experiment 1 - Genre classification

Use an additive experiment name such as `FMA_RIGHTS_SUPPORTED_7GENRE_V1`.

Primary features:

- Reuse only approved 75-feature rows or extract new features after approval
- Logistic Regression
- Random Forest
- RBF/linear SVM
- Gradient boosting if it improves macro F1 and stays practical
- Class-weight options for imbalance
- Artist-disjoint train/validation/test partitions
- Macro F1 and per-class F1

Proposed class set: Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Rock.

Pop remains outside the planning set due to insufficient metadata candidate support.

## Experiment 2 - Mood classification

Not approved for FMA: no usable rights-supported mood data.

MTG-Jamendo mood/theme metadata is not sufficient until individual track audio rights and intended-use scope are cleared.

## Experiment 3 - Music similarity

Future work should use cosine similarity on approved standardized feature vectors and artist-aware neighbor retrieval. No similarity model is trained now.

## Experiment 4 - Artist clustering

Aggregate approved track representations by artist. Report cluster stability and silhouette or related metrics only as exploratory structure. Do not claim genre ground truth.

## Experiment 5 - Explainability

- Random Forest or permutation importance
- SHAP only if dependencies and runtime are suitable
- Confusion matrices
- Per-class precision/recall/F1
- Correlation and leakage checks

## Train/validation/test plan

Create a new additive manifest after rights approval. Partition by artist, never by track. Exclude duplicate artist/title records and all multi-genre artist conflicts that would leak identity. Set a fixed seed and preserve the old Week 3 split unchanged.
