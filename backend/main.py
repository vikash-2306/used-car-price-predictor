"""FastAPI application for the Used Car Price Predictor.

Endpoints:
    GET  /health        - health check
    GET  /metadata      - dropdown options (brands, fuels, transmissions, owners)
    POST /predict       - validated car features -> estimated price in INR

Model is loaded once via lifespan. Every prediction is logged to SQLite.
"""

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Ensure project root and src are on path for src.* imports.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from backend.db import count_predictions, init_db, log_prediction
from backend.model_loader import (
    get_model_version,
    is_model_loaded,
    load_model,
    load_schema,
)
from backend.schemas import CarInput, MetadataResponse, PredictionResponse

# Module-level references set by the lifespan context manager.
_MODEL = None
_SCHEMA = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager: init DB + load model once at startup.

    Replaces deprecated @app.on_event("startup"). Model is loaded once
    here and never re-loaded per request (AGENTS.md Rule 6).
    """
    global _MODEL, _SCHEMA
    init_db()
    _MODEL = load_model()  # load_model called once at startup
    _SCHEMA = load_schema()
    yield
    # Cleanup (none needed for this demo-grade template).


app = FastAPI(
    title="Used Car Price Predictor (India)",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS restricted to localhost:5173 (Vite dev server).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "model_loaded": str(is_model_loaded())}


@app.get("/metadata", response_model=MetadataResponse)
def metadata() -> MetadataResponse:
    """Return dropdown options for the frontend."""
    # Derive unique categories from the model's fitted preprocessor levels.
    # The preprocessor stores categorical_levels from training data.
    preprocessor = _MODEL.preprocessor
    brands = sorted(preprocessor.categorical_levels.get("brand", []))
    fuels = sorted(preprocessor.categorical_levels.get("fuel", []))
    transmissions = sorted(preprocessor.categorical_levels.get("transmission", []))
    owners = sorted(preprocessor.categorical_levels.get("owner", []))
    return MetadataResponse(
        brands=brands,
        fuels=fuels,
        transmissions=transmissions,
        owners=owners,
    )


@app.post("/predict", response_model=PredictionResponse)
def predict(car_input: CarInput) -> PredictionResponse:
    """Predict used car price from validated features."""
    if not is_model_loaded():
        raise HTTPException(status_code=503, detail="Model not loaded")

    model = load_model()  # returns cached singleton, not per-request load

    # Build input dict for the preprocessor.
    input_dict = {
        "brand": car_input.brand,
        "year": car_input.year,
        "km_driven": car_input.km_driven,
        "fuel": car_input.fuel,
        "transmission": car_input.transmission,
        "owner": car_input.owner,
        "engine_cc": car_input.engine_cc,
    }

    # Construct a single-row DataFrame matching preprocessor expectations.
    import pandas as pd

    X_df = pd.DataFrame([input_dict])

    # Add car_age feature (same engineering as training).
    from src.constants import CURRENT_YEAR

    X_df["car_age"] = CURRENT_YEAR - X_df["year"]

    # Predict (model applies expm1 internally; clamps negatives to 0).
    predicted = float(model.predict(X_df)[0])
    predicted = max(0.0, predicted)

    # Log to SQLite.
    log_prediction(input_dict, predicted, get_model_version())

    return PredictionResponse(
        predicted_price_inr=round(predicted, 2),
        model_version=get_model_version(),
    )


@app.get("/predictions/count")
def predictions_count() -> dict[str, int]:
    """Return total prediction count (for verification)."""
    return {"count": count_predictions()}
