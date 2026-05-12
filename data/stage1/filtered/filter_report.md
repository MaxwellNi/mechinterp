# Stage 1 Filter Report

Method: drop
Pairs before: 50
Pairs after: 45
Audit-failed removed: 0
High-bias removed: 5

## Bias Scores

Before: {'mean': 0.7241910595003587, 'median': 0.7416843620842215, 'max': 0.785103632878066}
After: {'mean': 0.7182450349795052, 'median': 0.7385211175858863, 'max': 0.7715816909052163}

## Shallow Metrics Before

```json
{
  "style_logistic_regression": {
    "accuracy": 0.99,
    "auc": 0.9975999999999999,
    "f1": 0.9900990099009901
  },
  "tfidf_linear_svm": {
    "accuracy": 1.0,
    "auc": 1.0,
    "f1": 1.0
  },
  "tfidf_logistic_regression": {
    "accuracy": 1.0,
    "auc": 1.0,
    "f1": 1.0
  }
}
```

## Shallow Metrics After

```json
{
  "style_logistic_regression": {
    "accuracy": 0.9777777777777777,
    "auc": 0.9925925925925927,
    "f1": 0.9782608695652174
  },
  "tfidf_linear_svm": {
    "accuracy": 1.0,
    "auc": 1.0,
    "f1": 1.0
  },
  "tfidf_logistic_regression": {
    "accuracy": 1.0,
    "auc": 1.0,
    "f1": 1.0
  }
}
```

## Warnings

- None
