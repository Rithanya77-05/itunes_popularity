# Week 3 Phase 3 — Model Comparison

- Dataset: successful training and validation rows only; test data was not opened.
- All models used the same 75 features and official artist-aware split.
- Models were compared primarily by validation macro F1. No final winner is declared.

## Comparison

| Model | Train accuracy | Validation accuracy | Validation macro F1 | Validation weighted F1 | Fit seconds | Validation predict seconds |
|---|---:|---:|---:|---:|---:|---:|
| DummyClassifier | 0.1258 | 0.1235 | 0.0275 | 0.0272 | 0.033 | 0.000 |
| LogisticRegression | 0.5332 | 0.4476 | 0.4370 | 0.4375 | 0.220 | 0.002 |
| RandomForest | 1.0000 | 0.4569 | 0.4364 | 0.4368 | 1.122 | 0.068 |
| LinearSVM | 0.5243 | 0.4569 | 0.4356 | 0.4361 | 0.363 | 0.002 |
| RBFSVM | 0.7287 | 0.5058 | 0.4941 | 0.4948 | 0.285 | 0.089 |

## Candidate interpretation

- Best Phase 3 validation macro F1: **RBFSVM** (0.4941). This is a validation leader, not the final selection.
- The best nonlinear model improved on Logistic Regression. The best nonlinear candidate is RBFSVM at 0.4941, compared with Logistic Regression at 0.4370.
- For the leading model, Rock was easiest (F1 0.698) and Pop hardest (F1 0.286).
- Compare training and validation accuracy before concluding that a higher score generalizes; a larger gap indicates greater overfitting risk.
- Random Forest uses four workers and bounded depth. Linear SVM and RBF SVM use StandardScaler inside their pipelines. Training and validation timings are measured.

## Validation classification reports

### RandomForest

```text
               precision    recall  f1-score   support

   Electronic     0.5161    0.5926    0.5517        54
 Experimental     0.3889    0.1296    0.1944        54
         Folk     0.5077    0.6111    0.5546        54
      Hip-Hop     0.5370    0.5472    0.5421        53
 Instrumental     0.4444    0.4444    0.4444        54
International     0.3111    0.2642    0.2857        53
          Pop     0.3200    0.3019    0.3107        53
         Rock     0.5062    0.7593    0.6074        54

     accuracy                         0.4569       429
    macro avg     0.4414    0.4563    0.4364       429
 weighted avg     0.4418    0.4569    0.4368       429
```

Configuration: `{"estimator": "RandomForestClassifier", "parameters": {"class_weight": null, "max_depth": 20, "max_features": "sqrt", "min_samples_leaf": 1, "min_samples_split": 2, "n_estimators": 300, "n_jobs": 4, "random_state": 42}}`
Warnings: None

### LinearSVM

```text
               precision    recall  f1-score   support

   Electronic     0.4727    0.4815    0.4771        54
 Experimental     0.3438    0.2037    0.2558        54
         Folk     0.5147    0.6481    0.5738        54
      Hip-Hop     0.4714    0.6226    0.5366        53
 Instrumental     0.4423    0.4259    0.4340        54
International     0.3415    0.2642    0.2979        53
          Pop     0.3235    0.2075    0.2529        53
         Rock     0.5584    0.7963    0.6565        54

     accuracy                         0.4569       429
    macro avg     0.4335    0.4562    0.4356       429
 weighted avg     0.4339    0.4569    0.4361       429
```

Configuration: `{"estimator": "LinearSVC", "parameters": {"C": 1.0, "class_weight": null, "dual": "auto", "max_iter": 10000, "random_state": 42}, "pipeline": ["scaler", "classifier"]}`
Warnings: None

### RBFSVM

```text
               precision    recall  f1-score   support

   Electronic     0.5763    0.6296    0.6018        54
 Experimental     0.4286    0.2778    0.3371        54
         Folk     0.5645    0.6481    0.6034        54
      Hip-Hop     0.6122    0.5660    0.5882        53
 Instrumental     0.5273    0.5370    0.5321        54
International     0.3333    0.2830    0.3061        53
          Pop     0.2885    0.2830    0.2857        53
         Rock     0.6111    0.8148    0.6984        54

     accuracy                         0.5058       429
    macro avg     0.4927    0.5049    0.4941       429
 weighted avg     0.4933    0.5058    0.4948       429
```

Configuration: `{"estimator": "SVC", "parameters": {"C": 1.0, "class_weight": null, "gamma": "scale", "kernel": "rbf", "max_iter": -1, "random_state": 42}, "pipeline": ["scaler", "classifier"]}`
Warnings: None

## Visualizations

- `reports/week3/visualizations/phase3_validation_macro_f1.png`
- `reports/week3/visualizations/phase3_validation_accuracy.png`
- `reports/week3/visualizations/phase3_candidate_confusion_matrices.png`
- `reports/week3/visualizations/phase3_per_class_f1_comparison.png`
- `reports/week3/visualizations/phase3_training_time.png`

No test-set predictions, hyperparameter tuning, or explainability analysis were performed in Phase 3.
