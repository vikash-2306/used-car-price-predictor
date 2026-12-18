"""Load model.pkl and feature_schema.json once at startup.

The model is a joblib-serialized Pipeline (Preprocessor + RidgeRegression)
implemented in src/train.py and src/preprocess.py. Windows App Control blocks
sklearn C extensions, so the model uses numpy-only implementations. The classes
must be importable when joblib loads the pickle, so the project root is added
to sys.path here.
"""

import json
import sys
from pathlib import Path

import joblib

# Ensure project root is on path so joblib can import src.model.ModelPipeline
# when unpickling model.pkl (not __main__.ModelPipeline).
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Allow importing src modules when backend is the CWD.
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# Import model classes before joblib.load so pickle can resolve
# src.model.ModelPipeline instead of __main__.ModelPipeline.

MODEL_PATH = PROJECT_ROOT / "model.pkl"
FEATURE_SCHEMA_PATH = PROJECT_ROOT / "feature_schema.json"

_model = None
_schema = None


def load_model():
    """Load the trained pipeline from model.pkl (singleton)."""
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
        _model = joblib.load(MODEL_PATH)
    return _model


def load_schema():
    """Load feature_schema.json (singleton)."""
    global _schema
    if _schema is None:
        if not FEATURE_SCHEMA_PATH.exists():
            raise FileNotFoundError(f"Feature schema not found: {FEATURE_SCHEMA_PATH}")
        with open(FEATURE_SCHEMA_PATH, "r", encoding="utf-8") as f:
            _schema = json.load(f)
    return _schema


def get_model_version() -> str:
    """Return the model version string."""
    schema = load_schema()
    return schema.get("model_version", "unknown")


def is_model_loaded() -> bool:
    """Return True if model and schema are both loaded."""
    return _model is not None and _schema is not None
