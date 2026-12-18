---
name: model-eval
description: Use when training or evaluating the Ridge regression model for used car price prediction. Covers log1p target, MAE/R² reporting, and GridSearchCV alpha tuning.
---

# Model Evaluation Skill

## When to Use
You are modifying `src/train.py`, changing features, or tuning hyperparameters.

## Mandatory Steps

### 1. Confirm target transformation
The model MUST train on `log1p(price)`.
- Verify: `grep -n "log1p" src/train.py`
- Predictions MUST use `expm1` before computing MAE/R².

### 2. Confirm no data leakage
- `train_test_split` MUST happen before any fitting.
- `ColumnTransformer` + `Ridge` MUST be inside a single `Pipeline`.
- GridSearchCV MUST run on the training set only.

### 3. Run training
```bash
python src/train.py
```

### 4. Read the output
The script MUST print:

```
Train MAE: <value>
Test MAE:  <value>
Train R²:  <value>
Test R²:   <value>
Best alpha: <value>
```

### 5. Sanity checks
- Test MAE should be roughly in the range of ₹50,000–₹300,000 for this dataset.
- Test R² should be > 0.5. If < 0.5, check for leakage or missing features.
- If `expm1` produces negative prices, clamp to 0 and log a warning.

## Anti-Patterns
- Do not compute MAE/R² on log scale and call it "MAE in ₹".
- Do not fit `ColumnTransformer` on full data before split.
- Do not hardcode `alpha`; always use GridSearchCV output.
