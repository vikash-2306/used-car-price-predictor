# Used Car Price Predictor (India Market)

Production-grade used car price predictor for the India market. Users submit
car details (brand, year, km driven, fuel, transmission, owner, engine_cc) and
receive an estimated asking price in ₹.

## Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI + custom NumPy Ridge pipeline + joblib + SQLite |
| Frontend | React + Vite + Tailwind CSS |
| Model | Custom NumPy Ridge regression on `log1p(price)`, evaluated with `expm1` |
| Data | Synthetic ~2,030-row Indian used-car dataset (`src/generate_data.py`) |

## Core Contract

- `POST /predict` — validated car features → estimated price in ₹
- `GET /metadata` — dropdown options (brands, fuels, transmissions, owners) so the frontend never hardcodes data
- Every prediction is logged to SQLite with an input hash and output price

## Project Structure

```
used-car-price-predictor/
├── AGENTS.md              # Project-wide rules (non-negotiable)
├── .gitignore
├── README.md
├── .opencode/             # Agent rules & skills
│   ├── agents/
│   │   ├── backend-dev.md
│   │   ├── frontend-dev.md
│   │   └── reviewer.md
│   └── skills/
│       ├── feature-pipeline/
│   │   └── SKILL.md
│       ├── model-eval/
│   │   └── SKILL.md
│       └── ui-taste/
│           └── SKILL.md
├── screenshots/
│   └── prediction-result.png
├── src/
│   ├── constants.py       # Paths, column names, validation bounds
│   ├── generate_data.py   # Dataset generator (~2,030 rows, seeded)
│   ├── model.py           # RidgeRegression, ModelPipeline, CV, metrics (importable by backend)
│   ├── preprocess.py      # Cleaning + feature engineering (no leakage)
│   └── train.py           # Training script (Ridge, GridSearchCV, eval)
├── backend/
│   ├── main.py            # FastAPI app (lifespan, CORS, /health, /metadata, /predict)
│   ├── schemas.py         # Pydantic models (CarInput, PredictionResponse, MetadataResponse)
│   ├── db.py              # SQLite prediction logging
│   ├── model_loader.py    # joblib load at startup (singleton)
│   ├── requirements.txt
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_api.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx        # Automotive garage layout shell
│   │   ├── api.js         # fetch-only API client
│   │   ├── index.css      # Keyframes, gauges, spec-sheet styling
│   │   └── components/
│   │       ├── PredictForm.jsx   # Spec-sheet input controls
│   │       └── ResultCard.jsx    # SVG tachometer + odometer price readout
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js     # Vite dev proxy → http://localhost:8000
│   ├── tailwind.config.js # Amber accent, garage palette, animations
│   └── postcss.config.js
├── model.pkl              # Trained pipeline (gitignored if > 10 MB; see §5)
├── feature_schema.json    # Expected columns + model version
└── data/                  # Raw CSVs (gitignored)
```

## Setup & Run

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Git

### Backend

```bash
# From project root
cd D:\projects\used-car-price-predictor

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate.bat

# Install Python dependencies (Windows-safe module invocations;
# Device Guard blocks .exe shims such as uvicorn.exe/pytest.exe)
python -m pip install -r backend\requirements.txt
python -m pip install ruff pytest httpx2

# Train the model (generates model.pkl + feature_schema.json)
python src\train.py

# Start the backend
python -m uvicorn backend.main:app --port 8000
```

Backend runs at `http://localhost:8000`.

### Frontend

```bash
cd D:\projects\used-car-price-predictor\frontend
npm install
npm run dev   # dev server at http://localhost:5173
npm run build # production build
```

Frontend proxies `/api` to `http://localhost:8000` via Vite config.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /health` | GET | Health check |
| `GET /metadata` | GET | Dropdown options (brands, fuels, transmissions, owners) |
| `POST /predict` | POST | Predict price from car features |

### Sample `/predict` request

**PowerShell (`Invoke-RestMethod`):**

```powershell
$body = @{
    brand = "Maruti Suzuki"
    year = 2020
    km_driven = 45000
    fuel = "Petrol"
    transmission = "Manual"
    owner = "First"
    engine_cc = 1197
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/predict" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

**curl:**

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "Maruti Suzuki",
    "year": 2020,
    "km_driven": 45000,
    "fuel": "Petrol",
    "transmission": "Manual",
    "owner": "First",
    "engine_cc": 1197
  }'
```

### Sample response

```json
{
  "predicted_price_inr": 309369.55,
  "model_version": "1.0.0"
}
```

## Verification Commands

| Command | Purpose |
|---------|---------|
| `python src\train.py` | Train model; print MAE/R² |
| `python -m pytest backend\tests\ -v` | Run API test suite |
| `python -m ruff check .` | Lint Python |
| `cd frontend && npm run build` | Verify frontend compiles |
| `python -m uvicorn backend.main:app --port 8000` | Start backend |
| `cd frontend && npm run dev` | Start frontend dev server |

## Model Accuracy / Evaluation Metrics

### Dataset

The model was trained on a **synthetic ~2,030-row Indian used-car dataset**
generated by `src/generate_data.py` (seeded `random_state=42`, reproducible).
Columns: `brand`, `year`, `km_driven`, `fuel`, `transmission`, `owner`,
`engine_cc`, `price`. Raw strings like `"1248 CC"`, duplicates, and missing
values are included to exercise the cleaning pipeline.

> These metrics are measured on **synthetic data**, not real market
> transactions. They indicate model behavior on the synthetic test split and
> should not be interpreted as real-world pricing accuracy.

### Model

- **Algorithm:** Custom NumPy Ridge Regression trained on `log1p(price)`,
  evaluated on the original price scale via `expm1` inverse transform.
- **Alpha:** `0.1`, selected via 5-fold GridSearchCV on training data only.
- **Preprocessing:** Fits strictly on training folds (no leakage). Custom
  NumPy `Preprocessor` + `ModelPipeline` + `RidgeRegression` classes are
  used because Windows App Control / Device Guard blocks sklearn C extension
  DLLs on this machine; the closed-form Ridge solution
  `w = (XᵀX + αI)⁻¹Xᵀy` is mathematically identical to
  `sklearn.linear_model.Ridge(solver='auto')`.

### Results

| Metric | Value |
|--------|-------|
| 5-fold CV MAE | ₹50,223 |
| Train MAE | ₹49,236 |
| Test MAE | ₹52,102 |
| Train R² | 0.6907 |
| Test R² | 0.6941 (~69.41% variance explained) |

### Interpretation

- **Test MAE ≈ ₹52,102:** On average, the model's price estimate is off by
  about ₹52k on the synthetic test split.
- **Test R² ≈ 0.6941:** The model explains approximately 69.4% of the price
  variance on the synthetic test split.

## Prediction Screenshot

![Used Car Price Prediction Result](screenshots/prediction-result.png)

## Boundaries & Prohibitions

- `model.pkl` > 10 MB is gitignored (use Git LFS or document download
  instructions).
- `predictions.db` is gitignored.
- Raw data CSVs (`data/`) are gitignored.
- Frontend fetches all dropdown options from `/metadata` (no hardcoded
  brand/fuel/transmission/owner lists).
- No `axios`; `fetch` only.
- No authentication (demo-grade template).
- CORS restricted to `http://localhost:5173` in development.
- MAE/R² are always computed on the original ₹ scale via `expm1`, never on
  the log scale.

See `AGENTS.md` for the complete set of non-negotiable project-wide rules.
