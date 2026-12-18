# AGENTS.md

Project-wide rules for the Used Car Price Predictor (India market).

These rules are non-negotiable. Every agent (backend-dev, frontend-dev,
reviewer) must read this file before starting any task. No application code
may be written or changed unless it conforms to §2–§9.

---

## 1. Project Overview

**Product.** Production-grade Used Car Price Predictor for the India market.
Users submit car details (brand, year, km driven, fuel, transmission, owner,
engine_cc) and receive an estimated asking price in ₹.

**Stack.**
- Backend: FastAPI + scikit-learn + joblib + SQLite (prediction logging)
- Frontend: React + Vite + Tailwind CSS
- Model: Ridge regression trained on `log1p(price)`; evaluated with MAE and R²
  on the original price scale via `expm1` inverse transform
- Data: CarDekho used-car dataset (or equivalent CSV with columns
  brand, year, km_driven, fuel, transmission, owner, engine_cc, price)

**Core contract.**
- `POST /predict` — validated car features → estimated price in ₹
- `GET /metadata` — dropdown options (brands, fuels, transmissions, owners)
  so the frontend never hardcodes data
- Every prediction is logged to SQLite with an input hash and output price

**Non-goals.** No authentication, no model registry beyond `feature_schema.json`,
no batch jobs unless added via the feature-pipeline skill. This is a
demo-grade production template.

---

## 2. Hard Rules (Non-Negotiable)

| # | Rule | Verification |
|---|------|--------------|
| 1 | Model must train on `log1p(price)` and predict with `expm1` | `grep -n "log1p\|expm1" src/train.py backend/main.py` |
| 2 | Train/test split must be 80/20 with `random_state=42` | `grep -n "train_test_split" src/train.py` |
| 3 | Ridge `alpha` tuned via GridSearchCV on training set only | `grep -n "GridSearchCV\|Ridge" src/train.py` |
| 4 | Preprocessing must be inside a sklearn Pipeline (no leakage) | `grep -n "Pipeline\|ColumnTransformer" src/train.py` |
| 5 | API must validate input with Pydantic bounds (year 1990–2025, km ≥ 0, engine > 0) | `pytest backend/tests/test_api.py -k invalid` |
| 6 | Model loaded once at startup via `lifespan`, not per request | `grep -n "lifespan\|load_model" backend/main.py` |
| 7 | Frontend must not hardcode any data values; all options from `/metadata` | `grep -rn "Maruti\|Petrol\|Diesel" frontend/src/` returns only test fixtures |
| 8 | Every prediction logged to SQLite with input hash + output | `sqlite3 predictions.db "SELECT COUNT(*) FROM predictions"` |
| 9 | `ruff check .` passes with zero errors | `ruff check .` |
| 10 | `pytest` passes with zero failures | `pytest backend/tests/ -v` |
| 11 | Frontend must pass ui-taste review; no generic AI-slop patterns | `npx skills list | grep ui-taste` and manual visual check |

Any change that breaks a rule in §2 must be reverted before review.

---

## 3. Directory Structure

```
used-car-price-predictor/
├── AGENTS.md
├── .gitignore
├── README.md
├── .opencode/
│   ├── agents/
│   │   ├── backend-dev.md
│   │   ├── frontend-dev.md
│   │   └── reviewer.md
│   └── skills/
│       ├── feature-pipeline/
│       │   └── SKILL.md
│       ├── model-eval/
│       │   └── SKILL.md
│       └── ui-taste/
│           └── SKILL.md
├── src/
│   ├── train.py              # Training script: split, pipeline, GridSearchCV, eval
│   ├── preprocess.py         # Cleaning + feature engineering
│   └── constants.py          # Paths, column names, validation bounds
├── backend/
│   ├── main.py               # FastAPI app, lifespan model loading
│   ├── schemas.py            # Pydantic request/response models
│   ├── db.py                 # SQLite prediction logging
│   ├── model_loader.py       # joblib load at startup
│   ├── requirements.txt
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_api.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── components/
│   │       ├── PredictForm.jsx
│   │       └── ResultCard.jsx
│   ├── package.json
│   └── vite.config.js
├── model.pkl                 # Trained pipeline (gitignored if > 10 MB; see §5)
├── feature_schema.json       # Expected columns + model version
└── data/                     # raw CSVs (gitignored)
```

---

## 4. Essential Commands

| Command | Purpose | When |
|---------|---------|------|
| `python src/train.py` | Train model; save `model.pkl` + `feature_schema.json`; print MAE/R² | After data/preprocess changes |
| `pytest backend/tests/ -v` | Run API test suite | Before every commit |
| `ruff check .` | Lint all Python | Before every commit |
| `cd frontend && npm run build` | Verify frontend compiles | Before every commit |
| `uvicorn backend.main:app --reload` | Start backend | Manual verification |
| `cd frontend && npm run dev` | Start frontend dev server | Manual verification |
| `sqlite3 predictions.db "SELECT COUNT(*) FROM predictions"` | Verify prediction logging | After predict calls |
| `npx skills list | grep ui-taste` | Confirm ui-taste skill installed | Before frontend work |

---

## 5. Boundaries & Prohibitions

1. Do not commit `model.pkl` if > 10 MB; use Git LFS or document download instructions in `README.md`.
2. Do not commit `predictions.db`; add to `.gitignore`.
3. Do not commit raw data CSVs; add `data/` to `.gitignore`.
4. Do not hardcode brand/fuel/transmission/owner lists in the frontend; always fetch from `/metadata`.
5. Do not use `axios`; use `fetch`.
6. Do not add authentication unless explicitly requested; this is a demo-grade production template.
7. Do not weaken CORS beyond `http://localhost:5173` in development; document the production origin in `README.md`.
8. Do not compute MAE/R² on the log scale and label it "₹"; always inverse-transform with `expm1` first.
9. Do not fit preprocessing on the full dataset before the train/test split.
10. Do not hardcode `alpha`; always use the GridSearchCV output.

---

## 6. Definition of Done (per Feature)

A feature increment is complete only when all boxes are checked:

- [ ] Code follows style rules (`ruff check .` clean)
- [ ] At least one test covers the new behavior
- [ ] `pytest backend/tests/ -v` passes with zero failures
- [ ] `cd frontend && npm run build` passes with zero errors
- [ ] No hardcoded data in `frontend/src/` (except test fixtures/comments)
- [ ] If the model/DSP was touched: `python src/train.py` re-run and MAE + R² printed
- [ ] Frontend passes ui-taste review; no generic AI-slop patterns
- [ ] Reviewer reports `ACCEPTED` (see §9)

---

## 7. Subagents

Three specialist subagents live under `.opencode/agents/`. Delegate to them by role:

- **backend-dev** (`.opencode/agents/backend-dev.md`) — FastAPI endpoints,
  Pydantic schemas, ML training pipeline, SQLite logging,
  `src/train.py`, `src/preprocess.py`, `src/constants.py`, `backend/tests/`.
- **frontend-dev** (`.opencode/agents/frontend-dev.md`) — React + Vite +
  Tailwind UI, `frontend/src/**`, API calls, form validation, ui-taste rules.
- **reviewer** (`.opencode/agents/reviewer.md`) — Acceptance checks against
  §2 and §6. Runs `ruff check .`, `pytest`, `npm run build`, grep audits, and
  `npx skills list | grep ui-taste`; does not edit code (edit: deny).

Full specifications are in the referenced files. Read the agent file before
delegating to it.

---

## 8. Skills

Three reusable skills live under `.opencode/skills/`:

- **feature-pipeline** (`.opencode/skills/feature-pipeline/SKILL.md`) —
  End-to-end workflow for adding a new user-facing capability (backend
  endpoint + frontend UI + tests). Five steps: define scope → backend →
  frontend → acceptance → fix rejections.
- **model-eval** (`.opencode/skills/model-eval/SKILL.md`) — Workflow for
  training/evaluating the Ridge model: `log1p` target, 80/20 split, Pipeline
  + GridSearchCV on train only, `expm1` inverse transform, MAE/R² reporting,
  sanity checks (MAE ₹50,000–₹300,000, R² > 0.5).
- **ui-taste** (`.opencode/skills/ui-taste/SKILL.md`) — Anti-AI-slop UI
  workflow: layout/hierarchy/polish playbooks, no generic shadcn/ui boilerplate,
  visual hierarchy requirements, ui-taste takes precedence for layout/spacing/
  typography.

Full specifications are in the referenced files. Invoke the skill before
touching `src/train.py` or adding user-facing features.

---

## 9. Escalation

If the reviewer rejects an increment, send the reviewer's reason back to the
relevant dev agent (backend-dev or frontend-dev). Do not merge until the
reviewer reports `ACCEPTED`. If a subagent cannot satisfy a rule in §2, stop
and ask the user for a decision before proceeding. Do not weaken or work around
hard rules.
