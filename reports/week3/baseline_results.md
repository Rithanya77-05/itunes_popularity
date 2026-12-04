# Week 3 Baseline Classification

- Generated UTC: 2026-11-28T09:54:15.398380+00:00
- Dataset files read: training and validation feature CSVs only; test data was not opened.
- Successful rows: train 2,138; validation 429.
- Feature dimensions: 75.
- Classes: Electronic, Experimental, Folk, Hip-Hop, Instrumental, International, Pop, Rock.
- Training class distribution: Electronic 266, Experimental 266, Folk 268, Hip-Hop 268, Instrumental 266, International 269, Pop 268, Rock 267
- Python 3.12.10, scikit-learn 1.9.1; seed 42.

## Model configurations

- Dummy: `DummyClassifier(strategy='most_frequent', random_state=42)`.
- Logistic Regression: `StandardScaler -> LogisticRegression(solver='lbfgs', max_iter=2000, random_state=42, class_weight=None)`.
- Scaling is fitted inside the Pipeline using training data only. The installed scikit-learn version automatically uses multinomial fitting with `lbfgs`; the deprecated `multi_class` parameter is not set.
- No class weighting was used because training class counts are nearly balanced.

## Results

| Model | Train accuracy | Validation accuracy | Validation macro precision | Validation macro recall | Validation macro F1 | Validation weighted F1 | Fit seconds | Validation predict seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DummyClassifier | 0.1258 | 0.1235 | 0.0154 | 0.1250 | 0.0275 | 0.0272 | 0.033 | 0.000 |
| LogisticRegression | 0.5332 | 0.4476 | 0.4322 | 0.4469 | 0.4370 | 0.4375 | 0.220 | 0.002 |

Macro F1 computes F1 separately for each genre and then gives all eight genres equal weight. Weighted F1 also averages per-class F1, but weights each genre by its number of validation examples. Macro F1 therefore makes performance on less frequent genres visible instead of allowing larger classes to dominate.

## Classification reports

### DummyClassifier

```text
               precision    recall  f1-score   support

   Electronic     0.0000    0.0000    0.0000        54
 Experimental     0.0000    0.0000    0.0000        54
         Folk     0.0000    0.0000    0.0000        54
      Hip-Hop     0.0000    0.0000    0.0000        53
 Instrumental     0.0000    0.0000    0.0000        54
International     0.1235    1.0000    0.2199        53
          Pop     0.0000    0.0000    0.0000        53
         Rock     0.0000    0.0000    0.0000        54

     accuracy                         0.1235       429
    macro avg     0.0154    0.1250    0.0275       429
 weighted avg     0.0153    0.1235    0.0272       429
```

### LogisticRegression

```text
               precision    recall  f1-score   support

   Electronic     0.5263    0.5556    0.5405        54
 Experimental     0.2619    0.2037    0.2292        54
         Folk     0.5614    0.5926    0.5766        54
      Hip-Hop     0.5000    0.5283    0.5138        53
 Instrumental     0.4583    0.4074    0.4314        54
International     0.2830    0.2830    0.2830        53
          Pop     0.2889    0.2453    0.2653        53
         Rock     0.5775    0.7593    0.6560        54

     accuracy                         0.4476       429
    macro avg     0.4322    0.4469    0.4370       429
 weighted avg     0.4327    0.4476    0.4375       429
```

## Logistic Regression validation confusion matrix

Rows are true genres and columns are predicted genres; diagonal cells are correct predictions.

| True \ Predicted | Electronic | Experimental | Folk | Hip-Hop | Instrumental | International | Pop | Rock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Electronic | 30 | 3 | 2 | 12 | 3 | 1 | 2 | 1 |
| Experimental | 9 | 11 | 6 | 2 | 7 | 11 | 4 | 4 |
| Folk | 1 | 2 | 32 | 0 | 6 | 1 | 8 | 4 |
| Hip-Hop | 4 | 5 | 0 | 28 | 1 | 13 | 0 | 2 |
| Instrumental | 4 | 5 | 6 | 0 | 22 | 1 | 3 | 13 |
| International | 4 | 6 | 4 | 9 | 4 | 15 | 10 | 1 |
| Pop | 4 | 7 | 6 | 5 | 4 | 9 | 13 | 5 |
| Rock | 1 | 3 | 1 | 0 | 1 | 2 | 5 | 41 |

## Interpretation

- The majority-class Dummy baseline reaches validation accuracy 0.1235 and macro F1 0.0275. Its predictions are limited to one genre, so it is a minimum reference rather than a useful classifier.
- Logistic Regression reaches validation accuracy 0.4476 and macro F1 0.4370. Its train-to-validation accuracy gap is 0.0857.
- These are baseline results only. Random Forest, SVM, tuning, explainability, and any final test evaluation are intentionally deferred.

## Output files

- `experiments/week3_model_results.csv`
- `experiments/week3_model_results.json`
- `reports/week3/visualizations/baseline_model_comparison.png`
- `reports/week3/visualizations/logistic_regression_validation_confusion_matrix.png`
- `reports/week3/visualizations/logistic_regression_per_class_f1.png`
- `logs/week3_baseline_classification.log`
