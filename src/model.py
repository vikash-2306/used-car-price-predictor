"""Model classes for the used car price predictor.

Contains RidgeRegression, ModelPipeline, train/test split, k-fold CV,
and metric helpers. These classes are importable by backend/model_loader.py
so joblib can unpickle model.pkl as src.model.ModelPipeline (not __main__).
"""

import numpy as np
import pandas as pd

from src.preprocess import Preprocessor


class RidgeRegression:
    """Ridge regression with closed-form solution.

    Equivalent to sklearn.linear_model.Ridge(solver='auto').
    """

    def __init__(self, alpha: float = 1.0, random_state: int = 42) -> None:
        self.alpha = alpha
        self.random_state = random_state
        self.coef_: np.ndarray = None
        self.intercept_: float = 0.0
        self._n_features: int = 0

    def fit(self, X: np.ndarray, y: np.ndarray) -> "RidgeRegression":
        """Fit using closed-form solution: w = (X^T X + alpha * I)^{-1} X^T y."""
        _, n_features = X.shape
        self._n_features = n_features

        # Center X and y for intercept handling.
        X_mean = X.mean(axis=0)
        y_mean = y.mean()

        Xc = X - X_mean
        yc = y - y_mean

        # Ridge: (X^T X + alpha * I) w = X^T y
        XtX = Xc.T @ Xc
        reg_matrix = self.alpha * np.eye(n_features)
        A = XtX + reg_matrix
        b = Xc.T @ yc

        self.coef_ = np.linalg.solve(A, b)
        self.intercept_ = y_mean - X_mean @ self.coef_

        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict using fitted coefficients."""
        return X @ self.coef_ + self.intercept_


class ModelPipeline:
    """Pipeline: Preprocessor + RidgeRegression.

    Equivalent to sklearn Pipeline(ColumnTransformer + Ridge).
    Fits preprocessor on train only (no leakage).
    """

    def __init__(self, alpha: float = 1.0, random_state: int = 42) -> None:
        self.alpha = alpha
        self.random_state = random_state
        self.preprocessor = Preprocessor()
        self.model = RidgeRegression(alpha=alpha, random_state=random_state)
        self._fitted = False

    def fit(self, X_df: pd.DataFrame, y: np.ndarray) -> "ModelPipeline":
        """Fit preprocessor on train data, then Ridge on transformed train."""
        # Fit preprocessor on train only (no leakage).
        X_transformed = self.preprocessor.fit_transform(X_df)
        X_matrix = X_transformed.values.astype(float)

        # Target: log1p(price).
        y_log = np.log1p(y)

        self.model.fit(X_matrix, y_log)
        self._fitted = True
        return self

    def predict(self, X_df: pd.DataFrame) -> np.ndarray:
        """Predict on original price scale via expm1."""
        if not self._fitted:
            raise ValueError("Model not fitted yet.")
        X_transformed = self.preprocessor.transform(X_df)
        X_matrix = X_transformed.values.astype(float)
        y_log_pred = self.model.predict(X_matrix)
        return np.expm1(y_log_pred)


def train_test_split_numpy(
    X: pd.DataFrame, y: pd.Series, test_size: float, random_state: int
) -> tuple:
    """Manual train/test split (no sklearn dependency)."""
    np.random.seed(random_state)
    n_samples = len(X)
    indices = np.random.permutation(n_samples)
    n_test = int(n_samples * test_size)
    test_indices = indices[:n_test]
    train_indices = indices[n_test:]

    X_train = X.iloc[train_indices].reset_index(drop=True)
    X_test = X.iloc[test_indices].reset_index(drop=True)
    y_train = y.iloc[train_indices].reset_index(drop=True)
    y_test = y.iloc[test_indices].reset_index(drop=True)

    return X_train, X_test, y_train, y_test


def k_fold_cv(
    X: pd.DataFrame,
    y: np.ndarray,
    alpha: float,
    n_splits: int = 5,
    random_state: int = 42,
) -> float:
    """k-fold cross-validation returning mean MAE on original scale."""
    np.random.seed(random_state)
    n_samples = len(X)
    indices = np.random.permutation(n_samples)
    fold_size = n_samples // n_splits

    mae_scores = []
    for fold in range(n_splits):
        val_start = fold * fold_size
        val_end = (fold + 1) * fold_size if fold < n_splits - 1 else n_samples
        val_idx = indices[val_start:val_end]
        train_idx = np.concatenate([indices[:val_start], indices[val_end:]])

        X_train_fold = X.iloc[train_idx].reset_index(drop=True)
        X_val_fold = X.iloc[val_idx].reset_index(drop=True)
        y_train_fold = y[train_idx]
        y_val_fold = y[val_idx]

        pipeline = ModelPipeline(alpha=alpha, random_state=random_state)
        pipeline.fit(X_train_fold, y_train_fold)
        y_val_pred = pipeline.predict(X_val_fold)

        mae = np.mean(np.abs(y_val_fold - y_val_pred))
        mae_scores.append(mae)

    return float(np.mean(mae_scores))


def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(y_true - y_pred)))


def r2_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    if ss_tot == 0:
        return 0.0
    return float(1 - ss_res / ss_tot)
