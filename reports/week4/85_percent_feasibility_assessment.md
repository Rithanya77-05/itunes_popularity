# ArtistPulse Stage 0 — 85% Accuracy Feasibility Assessment

## Assessment

**85% accuracy is an ambitious stretch target, not a forecast or guarantee.** The current evidence does not support a claim that it is attainable. It is scientifically testable only on the proposed fresh, artist-disjoint evaluation set after all model choices are frozen.

The historical classifier is `StandardScaler → RBF SVM`. It achieved 50.58% validation accuracy / 0.4941 validation macro F1, then 44.29% historical-test accuracy / 0.4337 macro F1. The validation data was used for model comparisons and tuning; the historical test has already been evaluated. These values are useful context, not independent evidence for a new model.

## Why 85% is difficult

1. **Small effective training set:** The original experiment has 2,567 successful train + validation rows. The metadata-only expansion prototype estimates 2,477 new artist-grouped training rows after a deterministic per-artist cap, for about 5,044 training examples before any extraction failures.
2. **Limited independent artists:** FMA Small has 8,000 labeled tracks but 2,309 artists. After removing every original artist, 4,338 non-invalid tracks have a non-empty license field across only 480 artists; Instrumental has only 14 unseen artists. Track count overstates independent diversity.
3. **Ambiguous labels:** FMA uses eight broad top-level labels. Genres can overlap, and artist/curation labels are not a perfect description of each 30-second excerpt.
4. **Artist generalization is intentionally harder:** A valid fresh evaluation must exclude all artists from every original split. This prevents artist leakage but can expose real distribution shift.
5. **Current model gap:** The historical selected model's pre-test validation accuracy was 50.58%, versus 44.29% on its already-used test set. Its train-to-validation accuracy gap during selection was about 0.223.
6. **Representation limitations:** The 75 features are global summaries, losing local temporal structure. A pretrained representation may improve this, but neither an embedding nor fusion guarantees higher genre accuracy.
7. **Licensing and compute constraints:** Individual candidate audio rights have not been verified. MERT is non-commercially licensed and has no measured CPU throughput in this environment.

## Improvements with a defensible rationale

- **Add legally cleared unseen artists:** This is the strongest immediate data opportunity. The proposal shows a 614-track final evaluation and 616-track validation set can be constructed from fresh artists. The evaluation must remain locked.
- **Test music-specific pretrained features:** Frozen MERT embeddings could add timbre/music context not represented by handcrafted averages. Compare E1, E2, and E3 on identical tracks and splits; be prepared for no gain.
- **Control artist imbalance:** Use artist-grouped splits, cap or weight prolific artists based on a recorded rule, report artist-clustered uncertainty, and keep track-level as well as class-level metrics.
- **Use the right selection target:** Macro F1 is primary; report accuracy, precision/recall, weighted F1, per-class F1, confusion matrices, and runtime. A high overall accuracy with weak classes is not a robust eight-genre result.
- **Apply augmentation cautiously:** Train-only crops/time shifts or mild noise may improve robustness but can alter genre cues. First measure the effect on validation; keep all transformed copies with the source artist/track. Gain augmentation may be neutralized by normalization. Do not augment validation or evaluation audio.
- **Keep models proportionate to data/CPU:** Logistic Regression, Linear SVM, RBF SVM, and a bounded Random Forest provide a controlled first comparison. Do not add a neural classifier or large search without validation evidence.

## Evaluation confidence and decision rule

The proposed 614-track evaluation has about 33–92 examples per genre in the fixed deterministic prototype and 79 artists. At a hypothetical 85% accuracy, a simple independent-binomial approximation gives a 95% margin around **±2.8 percentage points** (`n=614`); artist clustering can make uncertainty wider, so use an artist-clustered bootstrap and show the actual result rather than relying on that approximation.

Pre-register a final pipeline and metric set. Choose the model on new validation macro F1, freeze its code/config/feature schema and manifest hashes, then evaluate the fresh final split once. Report accuracy and macro F1 with per-class results and uncertainty. Do not use the historical test score as a tuning signal, do not inspect the fresh final results during development, and do not revise the model after evaluation while still calling that result held out.

## Conclusion

The fresh-artist metadata supports a useful expanded experiment, but it does not establish that 85% is likely. First resolve per-track licensing, approve the new manifest, and run a small MERT CPU pilot. Treat any improvement as a measured result, not an expectation; if 85% is not achieved, report that plainly and investigate errors without weakening the evaluation protocol.
