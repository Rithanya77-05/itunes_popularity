# Week 3 Phase 4 — Controlled Hyperparameter Comparison

- Fit rows: training only (2,138 successful tracks); validation rows: 429.
- The test dataset was not opened. All preprocessing remains in model pipelines.
- Candidate selection metric: validation macro F1.
- Search was deliberately limited to ten prespecified candidates after Phase 3 showed that RBF SVM led validation macro F1, Random Forest overfit heavily, and the linear models were faster but scored lower.

## Tested candidates

| Model | Variant | Parameters | Validation macro F1 | Validation accuracy | Train accuracy | Fit s | Predict s | Warnings |
|---|---|---|---:|---:|---:|---:|---:|---|
| RBFSVM | C=1-gamma=0.01 | `{"C": 1.0, "gamma": 0.01}` | 0.4870 | 0.4988 | 0.6791 | 0.22 | 0.091 | None |
| RandomForest | larger-500 | `{"max_depth": 25, "max_features": 0.5, "min_samples_leaf": 1, "min_samples_split": 2, "n_estimators": 500}` | 0.4724 | 0.4895 | 1.0000 | 5.96 | 0.100 | None |
| RBFSVM | C=10-gamma=scale | `{"C": 10.0, "gamma": "scale"}` | 0.4483 | 0.4569 | 0.9935 | 0.34 | 0.094 | None |
| LogisticRegression | C=0.1 | `{"C": 0.1}` | 0.4481 | 0.4615 | 0.5210 | 0.15 | 0.002 | None |
| LogisticRegression | C=10 | `{"C": 10.0}` | 0.4421 | 0.4522 | 0.5379 | 0.45 | 0.002 | None |
| RandomForest | regularized-200 | `{"max_depth": 15, "max_features": "sqrt", "min_samples_leaf": 2, "min_samples_split": 5, "n_estimators": 200}` | 0.4382 | 0.4545 | 0.9981 | 0.74 | 0.049 | None |
| LinearSVM | C=10 | `{"C": 10.0}` | 0.4356 | 0.4569 | 0.5253 | 0.30 | 0.002 | None |
| LinearSVM | C=0.1 | `{"C": 0.1}` | 0.4351 | 0.4569 | 0.5196 | 0.25 | 0.002 | None |
| RBFSVM | C=0.1-gamma=scale | `{"C": 0.1, "gamma": "scale"}` | 0.3961 | 0.4196 | 0.4780 | 0.26 | 0.086 | None |
| RBFSVM | C=1-gamma=0.1 | `{"C": 1.0, "gamma": 0.1}` | 0.3647 | 0.3613 | 0.9986 | 0.35 | 0.081 | None |

The `converged` column records convergence-warning status. Any convergence warning is surfaced and candidates with warnings are not considered reliable.

## Runtime and interpretation

RBF SVM has a higher prediction cost than the linear models; Random Forest has higher fit and prediction cost and its train/validation accuracy gap must be considered. Changes in C or gamma trade margin complexity against fit; the chosen configuration should be judged by score stability and cost, not by a tiny validation improvement alone.

The chart is `reports/week3/visualizations/phase4_hyperparameter_comparison.png`.

No explainability calculation or final model selection is recorded in this report.
