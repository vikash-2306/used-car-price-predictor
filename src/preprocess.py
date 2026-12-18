"""Cleaning + feature engineering for the used-car dataset.

Steps:
    1. Drop duplicate rows.
    2. Parse engine_cc strings like "1248 CC" -> float.
    3. Fill missing numeric with median, categorical with mode.
    4. Feature engineering: car_age = current_year - year.
    5. One-hot encode categoricals (handle unknown categories at inference).

NOTE: Windows App Control blocks sklearn C extensions on this machine, so
preprocessing is implemented with pandas/numpy only. The concepts match the
sklearn Pipeline + ColumnTransformer approach: fit on train only, transform
train and test with the same fitted parameters (no leakage).
"""

import re

import numpy as np
import pandas as pd

from src.constants import (
    CATEGORICAL_COLUMNS,
    CURRENT_YEAR,
    NUMERIC_COLUMNS,
    TARGET_COLUMN,
)


def clean_engine_cc(value) -> float:
    """Parse engine_cc values that may be float or string like '1248 CC'."""
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        match = re.search(r"(\d+(?:\.\d+)?)", value)
        if match:
            return float(match.group(1))
    return np.nan


def load_and_clean(csv_path: str) -> pd.DataFrame:
    """Load CSV, drop duplicates, clean engine_cc, fill missing values."""
    df = pd.read_csv(csv_path)

    # Drop exact duplicates.
    df = df.drop_duplicates().reset_index(drop=True)

    # Clean engine_cc: parse "1248 CC" -> 1248.0.
    df["engine_cc"] = df["engine_cc"].apply(clean_engine_cc)

    # Fill missing numeric with median.
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)

    # Fill missing categorical with mode.
    for col in CATEGORICAL_COLUMNS:
        if col in df.columns:
            mode_val = df[col].mode()
            if not mode_val.empty:
                df[col] = df[col].fillna(mode_val.iloc[0])

    # Feature engineering: car_age.
    df["car_age"] = CURRENT_YEAR - df["year"]

    # Drop rows with missing target (price) - can't train without it.
    df = df.dropna(subset=[TARGET_COLUMN]).reset_index(drop=True)

    return df


class Preprocessor:
    """Fit on training data, transform train and test (no leakage).

    Equivalent to sklearn Pipeline(ColumnTransformer + OneHotEncoder).
    Stores fitted category levels and numeric medians from training data.
    """

    def __init__(self) -> None:
        self.numeric_columns: list[str] = []
        self.categorical_columns: list[str] = []
        self.numeric_medians: dict[str, float] = {}
        self.categorical_modes: dict[str, str] = {}
        self.categorical_levels: dict[str, list[str]] = {}
        self.feature_columns: list[str] = []

    def fit(self, df: pd.DataFrame) -> "Preprocessor":
        """Fit medians, modes, and category levels from training data only."""
        self.numeric_columns = NUMERIC_COLUMNS + ["car_age"]
        self.categorical_columns = CATEGORICAL_COLUMNS

        # Fit numeric medians (from train only).
        for col in self.numeric_columns:
            self.numeric_medians[col] = float(df[col].median())

        # Fit categorical modes and levels (from train only).
        for col in self.categorical_columns:
            mode_val = df[col].mode()
            self.categorical_modes[col] = mode_val.iloc[0] if not mode_val.empty else "Unknown"
            self.categorical_levels[col] = sorted(df[col].dropna().unique().tolist())

        # Build feature column list: numeric + one-hot categorical.
        cat_feature_names: list[str] = []
        for col in self.categorical_columns:
            for level in self.categorical_levels[col]:
                safe_level = str(level).replace(" ", "_").replace("-", "_").replace("/", "_")
                cat_feature_names.append(f"{col}_{safe_level}")
        self.feature_columns = self.numeric_columns + cat_feature_names

        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform using fitted parameters (no re-fitting)."""
        df = df.copy()

        # Fill missing numeric with fitted medians.
        for col in self.numeric_columns:
            if col in df.columns:
                df[col] = df[col].fillna(self.numeric_medians[col])

        # Fill missing categorical with fitted modes.
        for col in self.categorical_columns:
            if col in df.columns:
                df[col] = df[col].fillna(self.categorical_modes[col])

        # One-hot encode categoricals using fitted levels only (handle_unknown='ignore').
        encoded = pd.DataFrame(index=df.index)
        for col in self.categorical_columns:
            for level in self.categorical_levels[col]:
                safe_level = str(level).replace(" ", "_").replace("-", "_").replace("/", "_")
                col_name = f"{col}_{safe_level}"
                encoded[col_name] = (df[col] == level).astype(float)

        # Combine numeric + encoded categoricals.
        numeric_df = df[self.numeric_columns].astype(float)
        result = pd.concat([numeric_df, encoded], axis=1)

        # Ensure column order matches fit().
        result = result[self.feature_columns]

        return result

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fit then transform (convenience for training data)."""
        self.fit(df)
        return self.transform(df)


def split_xy(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Split into feature matrix X and target y."""
    feature_cols = NUMERIC_COLUMNS + ["car_age"] + CATEGORICAL_COLUMNS
    X = df[feature_cols]
    y = df[TARGET_COLUMN]
    return X, y
