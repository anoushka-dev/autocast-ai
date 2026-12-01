# AutoCast AI — Global Automotive Demand Forecasting

**A hackathon project for AI-based demand forecasting of car sales across 57 countries and 8 drivetrains.**

![Global Overview screenshot](docs/screenshot-overview.png)

## What it does

- Forecasts monthly passenger-car registrations by country and drivetrain (1–12 month horizons)
- Reports model accuracy honestly: validation and test WAPE against a Seasonal Naïve baseline
- Explains forecasts with deterministic, rule-based insights (no LLM, no paid APIs)
- Demonstrates how forecasts could feed inventory reorder logic (synthetic demo inventory)
- Documents its own data contract, quality report, and model card

## Stack

| Layer | Technology |
|---|---|
| Data | Ember Monthly EV Sales (CC BY 4.0), VehiclesDB (CC BY 4.0) |
| ML | XGBoost / Random Forest, scikit-learn, pandas, joblib |
| Backend | Flask, SQLAlchemy, SQLite |
| Frontend | React (Vite), Recharts, Axios |

## Architecture

    Ember CSV → validate_data.py → registrations.parquet
      → Colab/notebooks 04–05: features + model training + evaluation
      → models/autocast_global_v1.joblib  (GitHub Release v1.0-model)
      → Flask loads model at startup, serves 13 REST endpoints
      → React dashboard (6 pages) consumes only /api/*

One pipeline, two callers: training (notebooks) and inference (Flask) both call `backend/forecasting/features.py`. The API never reimplements feature logic.

## Quick start

### 1. Get the model artifact
Download `autocast_global_v1.joblib` and `global_model_v1.json` from [Release v1.0-model](../../releases/tag/v1.0-model) and place them in `models/` and `models/metadata/` respectively.

### 2. Backend
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python -m backend.database.init_db
    python -m backend.app
    # → http://localhost:5000

### 3. Frontend
    cd frontend && npm install && npm run dev
    # → http://localhost:5173

## What's in the repo

| Path | Purpose |
|---|---|
| `notebooks/01–05` | Data exploration, cleaning, EDA, training, evaluation |
| `backend/forecasting/` | Shared feature engineering + model wrapper |
| `backend/services/` | Business logic: forecast, insights, inventory |
| `backend/api/` | 5 blueprints, 13 endpoints |
| `frontend/src/` | React dashboard (6 pages) |
| `docs/` | Data contract, quality report, model card, architecture, demo script |
| `scripts/` | `validate_data.py` |
| `models/metadata/global_model_v1.json` | Model metadata (committed) |

## Documentation

- [`docs/dataset_sources.md`](docs/dataset_sources.md) — data contract and attribution
- [`docs/data_quality.md`](docs/data_quality.md) — coverage, missingness, structural breaks
- [`docs/model_card.md`](docs/model_card.md) — model limits and reproducibility
- [`docs/architecture.md`](docs/architecture.md) — layer separation and shared-pipeline rule
- [`docs/demo_script.md`](docs/demo_script.md) — 3-minute judge walkthrough
- [`docs/judge_qa.md`](docs/judge_qa.md) — prepared answers

## Attribution

- Registration data: **Ember** (ember-energy.org), CC BY 4.0
- Vehicle metadata: **VehiclesDB** (vehiclesdb.com), CC BY 4.0
- Inventory figures are **synthetic demonstration data**, not real dealer stock

## License

MIT (see `LICENSE`). Data retains its original licenses.

## Limitations

- Global model, autoregressive only — does not model policy, pricing, or macro drivers
- Germany BEV Dec 2023 / Jan 2024 excluded from training (Umweltbonus structural break)
- National registrations ≠ dealer sales ≠ inventory requirements
- Predictions are forecasts, not guaranteed demand