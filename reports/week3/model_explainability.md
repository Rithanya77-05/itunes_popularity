# Week 3 Phase 4 — Model Explainability

- Selected candidate: **RBFSVM**, chosen before test access.
- Random Forest impurity importance and Logistic Regression coefficients were computed using training data. Permutation importance used validation rows only.
- No test data was opened.

## Random Forest built-in feature importance

| Rank | Feature | Mean decrease in impurity |
|---:|---|---:|
| 1 | `spectral_contrast_2_mean` | 0.02226315 |
| 2 | `spectral_contrast_3_mean` | 0.02146505 |
| 3 | `spectral_centroid_std` | 0.02128584 |
| 4 | `spectral_rolloff_std` | 0.01970827 |
| 5 | `spectral_contrast_4_mean` | 0.01871952 |
| 6 | `spectral_contrast_5_mean` | 0.01774302 |
| 7 | `mfcc_1_mean` | 0.01754262 |
| 8 | `spectral_bandwidth_mean` | 0.01692972 |
| 9 | `spectral_contrast_6_mean` | 0.01666651 |
| 10 | `spectral_centroid_mean` | 0.01644202 |
| 11 | `mfcc_2_mean` | 0.01618407 |
| 12 | `mfcc_13_std` | 0.01578516 |
| 13 | `spectral_bandwidth_std` | 0.01545615 |
| 14 | `spectral_rolloff_mean` | 0.01521016 |
| 15 | `mfcc_12_std` | 0.01514256 |
| 16 | `spectral_contrast_5_std` | 0.01506960 |
| 17 | `mfcc_3_mean` | 0.01495888 |
| 18 | `zcr_std` | 0.01492763 |
| 19 | `mfcc_5_std` | 0.01489027 |
| 20 | `mfcc_13_mean` | 0.01486157 |

Impurity importance measures how much a feature reduced node impurity across the fitted trees. It can favor features with many possible split points and does not provide a causal explanation.

## Logistic Regression coefficients

Coefficients are for standardized feature values. Positive coefficients push the linear decision toward the named genre; negative coefficients push away from it, conditional on the other features.

### Electronic

Strong positive: `spectral_rolloff_mean` (+1.703), `spectral_centroid_mean` (+0.860), `spectral_contrast_2_std` (+0.520), `chroma_6_mean` (+0.481), `spectral_contrast_7_mean` (+0.427)
Strong negative: `spectral_bandwidth_mean` (-1.451), `zcr_mean` (-1.215), `spectral_centroid_std` (-0.530), `mfcc_1_std` (-0.460), `spectral_contrast_6_mean` (-0.449)

### Experimental

Strong positive: `rms_mean` (+0.765), `spectral_bandwidth_mean` (+0.704), `zcr_std` (+0.479), `chroma_6_mean` (+0.440), `spectral_contrast_3_mean` (+0.371)
Strong negative: `mfcc_1_mean` (-1.655), `spectral_centroid_std` (-0.847), `spectral_contrast_4_mean` (-0.607), `rms_std` (-0.425), `chroma_12_mean` (-0.380)

### Folk

Strong positive: `spectral_centroid_std` (+1.680), `spectral_bandwidth_mean` (+0.788), `mfcc_1_std` (+0.534), `zcr_mean` (+0.483), `spectral_contrast_2_mean` (+0.447)
Strong negative: `spectral_rolloff_mean` (-1.304), `mfcc_2_std` (-0.897), `chroma_6_mean` (-0.830), `spectral_centroid_mean` (-0.671), `spectral_rolloff_std` (-0.476)

### Hip-Hop

Strong positive: `mfcc_1_mean` (+1.187), `spectral_centroid_std` (+0.904), `rms_std` (+0.589), `mfcc_5_std` (+0.581), `chroma_7_mean` (+0.569)
Strong negative: `spectral_bandwidth_mean` (-1.475), `mfcc_1_std` (-0.838), `mfcc_2_mean` (-0.786), `zcr_mean` (-0.659), `chroma_8_mean` (-0.519)

### Instrumental

Strong positive: `mfcc_2_mean` (+0.508), `spectral_rolloff_mean` (+0.463), `chroma_9_mean` (+0.407), `zcr_mean` (+0.365), `spectral_contrast_6_mean` (+0.336)
Strong negative: `mfcc_1_mean` (-0.597), `spectral_centroid_std` (-0.484), `chroma_5_mean` (-0.478), `chroma_9_std` (-0.433), `spectral_contrast_3_std` (-0.357)

### International

Strong positive: `spectral_bandwidth_mean` (+0.652), `spectral_rolloff_std` (+0.567), `chroma_4_std` (+0.542), `chroma_5_mean` (+0.421), `spectral_contrast_6_mean` (+0.404)
Strong negative: `mfcc_1_mean` (-1.031), `spectral_contrast_2_mean` (-0.712), `chroma_4_mean` (-0.656), `mfcc_2_mean` (-0.635), `mfcc_3_mean` (-0.544)

### Pop

Strong positive: `spectral_bandwidth_mean` (+0.952), `zcr_mean` (+0.671), `mfcc_2_mean` (+0.537), `spectral_contrast_2_mean` (+0.532), `chroma_4_mean` (+0.419)
Strong negative: `spectral_centroid_mean` (-0.766), `chroma_3_mean` (-0.396), `mfcc_8_mean` (-0.321), `chroma_1_mean` (-0.315), `chroma_12_std` (-0.265)

### Rock

Strong positive: `mfcc_1_mean` (+1.822), `spectral_bandwidth_std` (+0.981), `spectral_contrast_2_mean` (+0.602), `mfcc_5_mean` (+0.562), `spectral_contrast_4_mean` (+0.553)
Strong negative: `spectral_rolloff_mean` (-0.829), `spectral_contrast_5_mean` (-0.750), `spectral_contrast_3_mean` (-0.709), `spectral_centroid_std` (-0.636), `rms_mean` (-0.593)

## Selected-model validation permutation importance

Each feature was shuffled independently five times on a 75%-sized validation subsample. The score is the reduction in macro F1; a larger positive value means the fitted model relied more on that feature for these validation rows.

| Rank | Feature | Mean macro-F1 decrease | Standard deviation |
|---:|---|---:|---:|
| 1 | `spectral_contrast_1_std` | 0.016351 | 0.003324 |
| 2 | `spectral_contrast_2_mean` | 0.016269 | 0.010016 |
| 3 | `spectral_contrast_4_std` | 0.016239 | 0.006802 |
| 4 | `spectral_centroid_std` | 0.016206 | 0.005711 |
| 5 | `mfcc_8_mean` | 0.015712 | 0.006142 |
| 6 | `spectral_contrast_6_std` | 0.015152 | 0.012717 |
| 7 | `spectral_contrast_2_std` | 0.013913 | 0.004677 |
| 8 | `chroma_4_std` | 0.013428 | 0.005336 |
| 9 | `chroma_5_mean` | 0.013318 | 0.003962 |
| 10 | `mfcc_5_std` | 0.012918 | 0.006397 |
| 11 | `rms_std` | 0.012831 | 0.006768 |
| 12 | `chroma_1_mean` | 0.012748 | 0.002629 |
| 13 | `chroma_11_std` | 0.012517 | 0.005369 |
| 14 | `mfcc_3_mean` | 0.012278 | 0.007228 |
| 15 | `chroma_8_mean` | 0.011534 | 0.006465 |
| 16 | `spectral_contrast_1_mean` | 0.010890 | 0.004633 |
| 17 | `mfcc_13_mean` | 0.010589 | 0.007077 |
| 18 | `mfcc_12_mean` | 0.009915 | 0.003339 |
| 19 | `spectral_contrast_5_mean` | 0.009869 | 0.002194 |
| 20 | `chroma_11_mean` | 0.009228 | 0.004422 |

### Feature-family summary

| Family | Sum of mean permutation importances |
|---|---:|
| Spectral | 0.175921 |
| Chroma | 0.147437 |
| MFCC | 0.124625 |
| RMS | 0.016142 |
| ZCR | 0.002027 |
| Tempo | -0.005786 |

Family sums are descriptive only: correlated features can share, mask, or distort individual permutation importance. Shuffling can also create unrealistic feature combinations. Importance and coefficient association do not establish musical causation, and permutation scores can be negative from finite-sample variation.

## Visualizations

- `reports/week3/visualizations/phase4_random_forest_top20_importance.png`
- `reports/week3/visualizations/phase4_logistic_regression_coefficients.png`
- `reports/week3/visualizations/phase4_selected_model_permutation_importance.png`

All explanations use the fixed 75-feature schema; no feature selection was performed.
