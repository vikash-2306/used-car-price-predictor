"""Project-wide constants: paths, column names, validation bounds."""

from pathlib import Path

# Root directory (one level up from src/)
ROOT_DIR = Path(__file__).resolve().parent.parent

# Data paths
DATA_DIR = ROOT_DIR / "data"
RAW_DATA_PATH = DATA_DIR / "used_cars.csv"

# Model artifacts
MODEL_PATH = ROOT_DIR / "model.pkl"
FEATURE_SCHEMA_PATH = ROOT_DIR / "feature_schema.json"

# Column names
TARGET_COLUMN = "price"
FEATURE_COLUMNS = [
    "brand",
    "year",
    "km_driven",
    "fuel",
    "transmission",
    "owner",
    "engine_cc",
]

NUMERIC_COLUMNS = ["year", "km_driven", "engine_cc"]
CATEGORICAL_COLUMNS = ["brand", "fuel", "transmission", "owner"]

ALL_COLUMNS = FEATURE_COLUMNS + [TARGET_COLUMN]

# Validation bounds (Pydantic)
YEAR_MIN = 1990
YEAR_MAX = 2025
KM_MIN = 0
ENGINE_CC_MIN = 0.0  # strictly > 0 in schema

# Train/test split
TEST_SIZE = 0.2
RANDOM_STATE = 42

# Model metadata
MODEL_NAME = "ridge_used_car_price_india"
MODEL_VERSION = "1.0.0"

# Current year for car_age feature engineering
CURRENT_YEAR = 2026
