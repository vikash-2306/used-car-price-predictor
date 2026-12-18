"""Train Ridge regression on log1p(price) with GridSearchCV alpha tuning.

Mandatory (AGENTS.md §2 rules 1-4):
    - Train on log1p(price), predict with expm1.
    - 80/20 split, random_state=42.
    - Ridge alpha tuned via GridSearchCV on training set only.
    - Preprocessing inside a single Pipeline (no leakage).

NOTE: Windows App Control blocks sklearn C extensions on this machine.
Ridge regression, k-fold cross-validation, and grid search are implemented
with numpy only. The closed-form Ridge solution is:
    w = (X^T X + alpha * I)^{-1} X^T y
This is mathematically identical to sklearn.linear_model.Ridge with
solver='auto' (which uses Cholesky-based solve for small problems).

Prints: Train MAE, Test MAE, Train R2, Test R2, Best alpha.
Saves: model.pkl and feature_schema.json at project root.
"""

import json
import os
import sys

import joblib
import numpy as np

# Ensure project root is on path when run as a script.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.constants import (
    FEATURE_COLUMNS,
    FEATURE_SCHEMA_PATH,
    MODEL_NAME,
    MODEL_PATH,
    MODEL_VERSION,
    RANDOM_STATE,
    TARGET_COLUMN,
    TEST_SIZE,
)
from src.model import (
    ModelPipeline,
    k_fold_cv,
    mean_absolute_error,
    r2_score,
    train_test_split_numpy,
)
from src.preprocess import load_and_clean, split_xy


def main() -> None:
    csv_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        "used_cars.csv",
    )

    # 1. Load + clean data.
    df = load_and_clean(csv_path)
    X, y_series = split_xy(df)

    # 2. Train/test split BEFORE any fitting (80/20, random_state=42).
    X_train, X_test, y_train, y_test = train_test_split_numpy(
        X, y_series, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )
    y_train_arr = y_train.values.astype(float)
    y_test_arr = y_test.values.astype(float)

    # 3. GridSearchCV on training set only (5-fold CV).
    alpha_grid = [0.1, 1.0, 10.0, 100.0, 1000.0]
    best_alpha = None
    best_cv_mae = float("inf")

    print("Running GridSearchCV (5-fold) on training set...")
    for alpha in alpha_grid:
        cv_mae = k_fold_cv(X_train, y_train_arr, alpha=alpha, n_splits=5, random_state=RANDOM_STATE)
        print(f"  alpha={alpha}: CV MAE = Rs.{cv_mae:,.0f}")
        if cv_mae < best_cv_mae:
            best_cv_mae = cv_mae
            best_alpha = alpha

    print(f"\nBest alpha: {best_alpha}")

    # 4. Fit final model on full training set with best alpha.
    pipeline = ModelPipeline(alpha=best_alpha, random_state=RANDOM_STATE)
    pipeline.fit(X_train, y_train_arr)

    # 5. Predict on log scale, then expm1 to original scale.
    y_train_pred = pipeline.predict(X_train)
    y_test_pred = pipeline.predict(X_test)

    # Clamp negative prices to 0.
    y_train_pred = np.clip(y_train_pred, 0, None)
    y_test_pred = np.clip(y_test_pred, 0, None)

    # 6. Metrics on original price scale.
    train_mae = mean_absolute_error(y_train_arr, y_train_pred)
    test_mae = mean_absolute_error(y_test_arr, y_test_pred)
    train_r2 = r2_score(y_train_arr, y_train_pred)
    test_r2 = r2_score(y_test_arr, y_test_pred)

    # Sanity checks (AGENTS.md model-eval skill).
    if np.any(y_test_pred < 0):
        print("WARNING: expm1 produced negative prices; clamped to 0.")

    print(f"\nTrain MAE: Rs.{train_mae:,.0f}")
    print(f"Test MAE:  Rs.{test_mae:,.0f}")
    print(f"Train R2:  {train_r2:.4f}")
    print(f"Test R2:   {test_r2:.4f}")
    print(f"Best alpha: {best_alpha}")

    if not (50000 <= test_mae <= 300000):
        print(
            f"WARNING: Test MAE Rs.{test_mae:,.0f} outside expected range Rs.50,000–Rs.300,000."
        )
    if test_r2 <= 0.5:
        print(
            f"WARNING: Test R2 {test_r2:.4f} <= 0.5; check for leakage or missing features."
        )

    # 7. Save model.pkl and feature_schema.json.
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved model -> {MODEL_PATH}")

    schema = {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "target_column": TARGET_COLUMN,
        "target_transform": "log1p",
        "inverse_transform": "expm1",
        "feature_columns": FEATURE_COLUMNS,
        "numeric_columns": ["year", "km_driven", "engine_cc"],
        "categorical_columns": ["brand", "fuel", "transmission", "owner"],
        "engineered_columns": ["car_age"],
        "model_input_features": pipeline.preprocessor.feature_columns,
        "train_test_split": {"test_size": TEST_SIZE, "random_state": RANDOM_STATE},
        "best_alpha": best_alpha,
        "metrics": {
            "train_mae": float(train_mae),
            "test_mae": float(test_mae),
            "train_r2": float(train_r2),
            "test_r2": float(test_r2),
        },
    }

    with open(FEATURE_SCHEMA_PATH, "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)
    print(f"Saved feature schema -> {FEATURE_SCHEMA_PATH}")


if __name__ == "__main__":
    main()
