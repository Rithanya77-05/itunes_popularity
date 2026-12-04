# ArtistPulse Week 3 — Final Genre Classification Report

## Objective and dataset

Classify FMA audio into eight top-level genres from the existing 75 handcrafted audio features. No new audio features or datasets were introduced.
- Successful training rows: 2,138; validation rows: 429; final fit total: 2,567.
- Held-out test rows: 429.
- The failed silent track 107535 is excluded; metadata columns are not model inputs.
- The official artist-aware splits were preserved. Test data was opened only after the selected pipeline was trained and saved.

## Baseline and candidate comparison

| Model | Validation accuracy | Validation macro F1 | Fit seconds |
|---|---:|---:|---:|
| DummyClassifier | 0.1235 | 0.0275 | 0.033 |
| LogisticRegression | 0.4476 | 0.4370 | 0.220 |
| RandomForest | 0.4569 | 0.4364 | 1.122 |
| LinearSVM | 0.4569 | 0.4356 | 0.363 |
| RBFSVM | 0.5058 | 0.4941 | 0.285 |

## Hyperparameter experiments

| Candidate | Configuration | Validation macro F1 | Fit seconds |
|---|---|---:|---:|
| RBFSVM / C=1-gamma=0.01 | `{"C": 1.0, "gamma": 0.01}` | 0.4870 | 0.215 |
| RandomForest / larger-500 | `{"max_depth": 25, "max_features": 0.5, "min_samples_leaf": 1, "min_samples_split": 2, "n_estimators": 500}` | 0.4724 | 5.961 |
| RBFSVM / C=10-gamma=scale | `{"C": 10.0, "gamma": "scale"}` | 0.4483 | 0.339 |
| LogisticRegression / C=0.1 | `{"C": 0.1}` | 0.4481 | 0.148 |
| LogisticRegression / C=10 | `{"C": 10.0}` | 0.4421 | 0.448 |
| RandomForest / regularized-200 | `{"max_depth": 15, "max_features": "sqrt", "min_samples_leaf": 2, "min_samples_split": 5, "n_estimators": 200}` | 0.4382 | 0.745 |
| LinearSVM / C=10 | `{"C": 10.0}` | 0.4356 | 0.296 |
| LinearSVM / C=0.1 | `{"C": 0.1}` | 0.4351 | 0.249 |
| RBFSVM / C=0.1-gamma=scale | `{"C": 0.1, "gamma": "scale"}` | 0.3961 | 0.259 |
| RBFSVM / C=1-gamma=0.1 | `{"C": 1.0, "gamma": 0.1}` | 0.3647 | 0.352 |

## Final model selection

- Selected: **RBFSVM**, `StandardScaler → SVC(kernel='rbf', C=1, gamma='scale')`.
- Selection was based only on validation macro F1 (0.4941), with generalization gap, runtime, and configuration simplicity considered.
- Rationale: Selected using validation results only. The original RBF SVM had the highest validation macro F1 of all Phase 3 models and Phase 4 tested configurations (0.4941). Its closest tuned alternative (C=1, gamma=0.01) scored 0.4870, a small decrease, with similar prediction cost. The standard gamma='scale' configuration is simpler and marginally stronger. Its train-validation gap (0.2229) is notable but materially smaller than the original Random Forest's 0.5431 gap; the model also has practical CPU fit and prediction time. Linear models are much faster but had lower validation macro F1. No test data or test results were used.

## Final training and evaluation

- Fit on 2,567 combined successful train + validation rows.
- Final pipeline fit: 0.391 s.
- Test prediction: 0.110 s for 429 tracks.

| Split | Accuracy | Macro precision | Macro recall | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|
| Train (seen during fit) | 0.7245 | 0.7305 | 0.7245 | 0.7244 | 0.7244 |
| Validation (seen during fit) | 0.7296 | 0.7314 | 0.7289 | 0.7261 | 0.7267 |
| Test (held out) | 0.4429 | 0.4353 | 0.4435 | 0.4337 | 0.4333 |

Train and validation metrics below are reported for the refitted pipeline, but both subsets were included in fitting; only the test row is a held-out estimate.

### Final held-out test per-genre results

| Genre | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Electronic | 0.3958 | 0.3519 | 0.3725 | 54 |
| Experimental | 0.3824 | 0.2407 | 0.2955 | 54 |
| Folk | 0.5323 | 0.6226 | 0.5739 | 53 |
| Hip-Hop | 0.5690 | 0.6111 | 0.5893 | 54 |
| Instrumental | 0.3803 | 0.5000 | 0.4320 | 54 |
| International | 0.4167 | 0.3774 | 0.3960 | 53 |
| Pop | 0.3500 | 0.2593 | 0.2979 | 54 |
| Rock | 0.4559 | 0.5849 | 0.5124 | 53 |

### Final held-out test classification report

```text
               precision    recall  f1-score   support

   Electronic     0.3958    0.3519    0.3725        54
 Experimental     0.3824    0.2407    0.2955        54
         Folk     0.5323    0.6226    0.5739        53
      Hip-Hop     0.5690    0.6111    0.5893        54
 Instrumental     0.3803    0.5000    0.4320        54
International     0.4167    0.3774    0.3960        53
          Pop     0.3500    0.2593    0.2979        54
         Rock     0.4559    0.5849    0.5124        53

     accuracy                         0.4429       429
    macro avg     0.4353    0.4435    0.4337       429
 weighted avg     0.4350    0.4429    0.4333       429
```

The final test confusion matrix is in `reports/week3/visualizations/phase5_final_test_confusion_matrix.png`.

- Test macro F1 is **0.0604 lower** than the pre-test validation score. This is a generalization gap; the model was not changed after seeing this result.
- Hip-Hop and Folk had the highest test per-class F1; Experimental and Pop were the weakest.
- Common confusions included Electronic → Instrumental (10 tracks), Experimental → Instrumental (10) or Rock (9), and Pop → Rock (10).

## Explainability findings

Random Forest impurity importance emphasized spectral contrast and spectral summary statistics. Selected-model validation permutation importance also ranked spectral contrast, centroid spread, MFCC, and chroma features near the top.

| Rank | Feature | Validation macro-F1 decrease |
|---:|---|---:|
| 1 | `spectral_contrast_1_std` | 0.016351 |
| 2 | `spectral_contrast_2_mean` | 0.016269 |
| 3 | `spectral_contrast_4_std` | 0.016239 |
| 4 | `spectral_centroid_std` | 0.016206 |
| 5 | `mfcc_8_mean` | 0.015712 |
| 6 | `spectral_contrast_6_std` | 0.015152 |
| 7 | `spectral_contrast_2_std` | 0.013913 |
| 8 | `chroma_4_std` | 0.013428 |
| 9 | `chroma_5_mean` | 0.013318 |
| 10 | `mfcc_5_std` | 0.012918 |

Importance indicates fitted-model reliance/association, not causation. Correlated handcrafted features can share or distort measured importance.

## Inference and reproducibility

- Saved pipeline: `models/genre_classifier.joblib`; metadata: `models/genre_classifier_metadata.json`.
- `predict_proba` supported: False. The selected SVC was not fitted with probability estimation; inference returns a class label without fabricated probabilities.
- Sample inference input uses three existing training feature rows and contains no labels. See `reports/week3/sample_genre_features.csv` and `reports/week3/sample_genre_predictions.csv`.
- Re-run baselines: `python scripts/run_genre_baselines.py`.
- Compare candidates: `python scripts/compare_genre_models.py`.
- Tune candidates: `python scripts/tune_genre_models.py`.
- Explain features: `python scripts/explain_genre_models.py`.
- Final train/test workflow: `python scripts/evaluate_final_genre_model.py` (the script protects existing final artifacts and performs one test evaluation).
- Final train/test workflow: run `python scripts/evaluate_final_genre_model.py` once on a clean output tree; it refuses to overwrite completed artifacts.
- Inference: `python scripts/predict_genre.py --input reports/week3/sample_genre_features.csv --output reports/week3/predictions_from_cli.csv`.
- CLI smoke test output: `reports/week3/sample_genre_predictions_cli.csv`.

## Limitations

The classifier uses handcrafted 30-second audio summaries and the FMA genre labels, which can be subjective or overlapping. The single artist-aware holdout has finite sample uncertainty. RBF SVM has higher prediction cost than linear models and does not provide probabilities in this configuration. Validation permutation importance is sensitive to correlated features and the finite repeat count.

## Visualizations

- `reports/week3/visualizations/phase5_final_test_confusion_matrix.png`
- `reports/week3/visualizations/phase5_final_model_performance_summary.png`
- `reports/week3/visualizations/phase5_train_validation_test_metrics.png`
- `reports/week3/visualizations/phase5_final_test_per_class_f1.png`

No Week 4 work was started.
