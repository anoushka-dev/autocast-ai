# AutoCast AI

**Global Automotive Demand Forecasting & Inventory Intelligence**

AutoCast AI is a data-driven automotive market intelligence prototype that analyzes monthly electric-vehicle (EV) registration data, forecasts future registrations by country and drivetrain, and demonstrates how forecasts can support inventory-planning decisions.

> **Important data distinction:** The source dataset contains monthly first-time passenger-car registrations by country/economy and drivetrain. These are registrations, not OEM wholesale sales, dealer retail sales, orders, or actual inventory. In this project, registrations are used as a market-demand proxy. Inventory figures and recommendations are synthetic demo data and must not be interpreted as real dealer stock or operational purchasing advice.

---

## Table of contents

- [Highlights](#highlights)
- [Project scope](#project-scope)
- [Dataset](#dataset)
- [Data pipeline](#data-pipeline)
- [Forecasting and evaluation](#forecasting-and-evaluation)
- [Application architecture](#application-architecture)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Getting started](#getting-started)
- [Backend API](#backend-api)
- [Model artifacts](#model-artifacts)
- [Data quality and limitations](#data-quality-and-limitations)
- [Demo inventory disclaimer](#demo-inventory-disclaimer)
- [Development commands](#development-commands)
- [Roadmap](#roadmap)
- [Acknowledgements and attribution](#acknowledgements-and-attribution)

## Highlights

- Explore historical EV registrations across countries and drivetrain categories.
- Compare market trends and drivetrain adoption over time.
- Generate forecasts for up to 12 monthly horizons.
- Compare a trained machine-learning model with a seasonal-naive baseline.
- View model evaluation metrics and generated insights.
- Explore a clearly labelled synthetic inventory-planning demonstration.
- Use a Flask REST API with a React dashboard.

## Project scope

AutoCast AI brings together a reproducible data preparation workflow, time-series forecasting, a REST API, and a dashboard. The current implementation focuses on country–drivetrain registration series. It is a prototype for market intelligence and decision support, not a production automotive demand-planning system.

### Current cleaned-data snapshot

| Measure | Value |
|---|---:|
| Countries/economies represented | 57 |
| Country–drivetrain series | 304 |
| Cleaned records | 33,064 |
| Date range | 2005-01-01 to 2026-10-01 |
| Source frequency | Monthly |
| Forecast horizons | 1–12 months |

The country panel is the set of country/economy series retained by the cleaning workflow. It should not be described as a verified, complete global census.

## Dataset

The project uses Ember's **Monthly EV Sales Data**:

- Source: <https://ember-energy.org/data/monthly-ev-sales-data/>
- Granularity: monthly first-time passenger-car registrations by country/economy and drivetrain.
- Coverage: varies by country/economy and series; not every series begins in 2005 or has observations for every month.
- License: the dataset has been identified as CC BY 4.0 in the project workflow. Check the exact release's license and attribution requirements before redistributing the data or derived files.

The source's use of “sales” in its dataset title should not be taken to mean that every record is an OEM sale or dealer transaction. In this project, the modeled target is the reported registration count.

## Data pipeline

The notebooks document the project workflow:

1. **Data exploration** — inspect the source file, schema, coverage, and data types.
2. **Data cleaning** — separate country/economy rows from aggregate drivetrain rows; standardize fields; assess country–drivetrain series; and build monthly series.
3. **Exploratory analysis** — analyze market concentration, drivetrain mix, adoption trends, geography, and seasonality.
4. **Model training** — build supervised learning examples from historical observations and train candidate forecasting models.
5. **Model evaluation** — compare candidates with chronological validation and a later held-out test period.

### Cleaning decisions

- Aggregate drivetrain rows are kept separately from country-level observations and are not mixed into country-level training.
- Country–drivetrain series with insufficient history and structurally-zero series are excluded according to the notebook's cleaning rules.
- Missing months introduced when aligning a series to a monthly calendar remain missing (`NaN`); they are not silently converted to zero.
- A `was_missing` indicator is retained so inserted missing-month rows can be identified.
- Duplicate country–drivetrain–date keys are checked during cleaning.

Processed outputs include:

- `data/processed/registrations.parquet`
- `data/processed/aggregates.parquet`
- `data/processed/series_metadata.parquet`
- `data/processed/processed_sample.csv`

The raw source file is expected at `data/raw/monthly_ev_sales.csv` when running the notebooks. Do not commit large source or generated files unless your repository policy requires it.

## Forecasting and evaluation

### Forecasting approach

The project formulates forecasting as a country–drivetrain panel problem. The feature set uses historical registration values and time-derived information, including lagged values and shifted rolling statistics. Forecasts are generated for monthly horizons 1 through 12.

Candidate approaches evaluated:

- Random Forest Regressor
- XGBoost Regressor
- Seasonal Naive baseline

The evaluation workflow uses chronological origins rather than random train/test splitting. Models are retrained using only data available at each validation origin to avoid training on observations from the future relative to that origin.

### Reported evaluation results

The following are the recorded aggregate metrics from the project's corrected evaluation run. WAPE is shown as a percentage; lower is better.

| Evaluation period | Model | MAE | RMSE | WAPE |
|---|---|---:|---:|---:|
| Validation | Random Forest | 3,300.90 | 14,849.81 | 15.86% |
| Validation | XGBoost | 3,476.85 | 16,977.82 | 16.71% |
| Validation | Seasonal Naive | 3,605.91 | 17,440.68 | 17.33% |
| Final test | XGBoost | 3,855.82 | 17,939.53 | 18.87% |
| Final test | Seasonal Naive | 4,817.01 | 23,870.59 | 23.58% |
| Final test | Random Forest | 5,350.74 | 28,125.25 | 26.19% |

**Deployment choice:** XGBoost (`XGBRegressor`) was selected for the current deployed artifact because it achieved the best result on the recorded final test period. Random Forest performed best on aggregate validation metrics, so it would be inaccurate to describe XGBoost as the validation winner.

**Evaluation caveat:** The final test results were used as part of the practical model-selection decision for this prototype. For a stricter production model-selection process, retain a new untouched test period after model selection.

### Forecast interpretation

Forecast values are estimates of future monthly registrations for the selected country/economy and drivetrain. They are not guaranteed outcomes, and accuracy can vary by market, drivetrain, forecast horizon, reporting coverage, and structural changes.

## Application architecture

At a high level, the application consists of:

- **Data and ML layer:** cleaned registration data, feature generation, trained forecasting model, and model metadata.
- **Flask backend:** REST endpoints for dashboard summaries, market exploration, forecasts, insights, inventory demonstration, and data quality.
- **SQLite database:** local persistence for the application's historical registration records and demo-related data.
- **React frontend:** dashboard pages for overview, market intelligence, forecasting, AI insights, and inventory intelligence.

### Main dashboard areas

- Global Overview
- Market Intelligence
- Demand Forecasting
- AI Insights
- Inventory Intelligence

## Technology stack

| Layer | Technologies |
|---|---|
| Data processing | Python, pandas, NumPy, Parquet |
| Machine learning | scikit-learn, XGBoost, joblib |
| Backend | Flask, Flask-CORS, SQLAlchemy |
| Database | SQLite |
| Frontend | React, JavaScript, Vite |
| Analysis | Jupyter Notebook, Matplotlib/Seaborn (where used in notebooks) |
| Version control | Git, GitHub |

Refer to the backend requirements file and `frontend/package.json` for the exact dependency versions used by your checkout.

## Repository structure

```text
autocast-ai/
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda.ipynb
│   ├── 04_model_training.ipynb
│   └── 05_model_evaluation.ipynb
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── ...
│   └── forecasting/
├── frontend/
│   ├── src/
│   ├── package.json
│   └── ...
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
├── models/
│   ├── autocast_global_v1.joblib
│   └── metadata/
│       └── global_model_v1.json
├── docs/
├── scripts/
├── tests/
├── .devcontainer/
├── .gitignore
└── README.md
```

Some folders or filenames may differ by branch or local checkout. The structure above reflects the project layout used during development; keep this README aligned with the actual repository when files are renamed.

## Getting started

### Prerequisites

- Python 3.11 recommended for the current development environment.
- Node.js and npm compatible with the installed Vite version.
- Git.
- The cleaned Parquet data and trained model artifacts, or the raw dataset and notebooks to reproduce them.

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd autocast-ai
```

Replace `<YOUR_REPOSITORY_URL>` with the repository URL.

### 2. Set up the Python environment

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Install backend dependencies using the requirements file present in your checkout. For example, if it is `backend/requirements.txt`:

```bash
pip install -r backend/requirements.txt
```

If your repository stores the requirements file elsewhere, use that path instead.

### 3. Prepare the data and model

The backend expects the processed data and model paths configured in `backend/config.py`.

- Place the source CSV at `data/raw/monthly_ev_sales.csv` before running the notebooks from the beginning.
- Run notebooks `01` through `05` in order to reproduce exploration, cleaning, training, and evaluation.
- Ensure the processed Parquet files exist under `data/processed/`.
- Ensure the deployment artifact exists at `models/autocast_global_v1.joblib` and its metadata at `models/metadata/global_model_v1.json`.

If the prepared artifacts are already available, you do not need to retrain the model just to run the dashboard.

### 4. Start the Flask backend

From the repository root, use the project's Flask application entry point:

```bash
flask --app backend.app run --debug --host 0.0.0.0 --port 5000
```

If your local package layout requires a different import path or environment variables, use the startup command configured for your checkout. The API is expected at `http://localhost:5000`.

Check the health endpoint:

```bash
curl http://localhost:5000/api/health
```

List registered routes:

```bash
flask --app backend.app routes
```

### 5. Start the React frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (commonly `http://localhost:5173`). Make sure the frontend API base URL points to the running Flask backend. Check `frontend/src/api.js` for the current configuration.

### 6. Quality checks

From `frontend/`:

```bash
npm run lint
npm run build
```

Run backend tests from the repository root using the test command configured in your project. For a standard pytest setup:

```bash
python -m pytest
```

## Backend API

The following routes were registered and verified during development. Confirm the live route list with `flask --app backend.app routes` if your checkout has changed.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health check |
| GET | `/api/dashboard/summary` | Dashboard summary metrics |
| GET | `/api/markets/countries` | Available country/economy series |
| GET | `/api/markets/drivetrains` | Available drivetrain categories |
| GET | `/api/markets/trends` | Historical market trends |
| GET | `/api/markets/comparison` | Market/drivetrain comparison |
| GET | `/api/forecast/models` | Available model information |
| POST | `/api/forecast/generate` | Generate a forecast |
| GET | `/api/forecast/metrics` | Model evaluation metrics |
| GET | `/api/forecast/history` | Forecast history or related records |
| GET | `/api/insights` | Market and series insights |
| GET | `/api/inventory` | Retrieve synthetic demo inventory information |
| POST | `/api/inventory/recommend` | Generate a synthetic inventory recommendation |
| GET | `/api/data/quality` | Data quality summary |
| POST | `/api/data/upload` | Data upload endpoint |

Request parameters and response schemas are defined by the backend route and service implementations. Refer to those files for the authoritative API contract.

## Model artifacts

The current deployment artifact is:

- Model: `models/autocast_global_v1.joblib`
- Metadata: `models/metadata/global_model_v1.json`
- Algorithm: XGBoost Regressor
- Model version: `autocast_global_v1`
- Training cutoff: `2025-10-01`
- Recorded final test WAPE: `18.87%`

The artifact was smoke-tested by loading it and generating 12 monthly forecasts for a country–drivetrain series. The artifact's training cutoff is October 2025; this should not be confused with the latest observation available in the cleaned dataset (October 2026).

## Data quality and limitations

- Country/economy coverage and start dates vary across series.
- The latest year may be incomplete. In the recorded snapshot, 2026 contains data through October only.
- Some months are missing. Missing values are not equivalent to zero registrations.
- Some series have structural zeros or limited history and are filtered during preparation.
- Reporting delays and revisions may affect recent observations.
- Aggregated totals across the retained country panel are not necessarily a complete global total.
- Historical relationships may change due to policy, incentives, supply constraints, economic conditions, product availability, and other factors not represented in the current feature set.
- Forecast errors generally differ across markets and horizons; aggregate metrics do not guarantee accuracy for an individual country or drivetrain.

## Demo inventory disclaimer

The inventory module is a demonstration of how forecasts could feed inventory-planning logic. Its inventory quantities are synthetic demo values, not actual dealer stock, OEM stock, orders, shipments, or supply-chain records. Recommendations depend on simplifying assumptions such as recent registration averages, coverage months, and lead-time demand. They must not be used for real purchasing or replenishment decisions without validated operational data and business rules.

## Development commands

Useful commands from the repository root or relevant subdirectory:

```bash
# Show registered Flask routes
flask --app backend.app routes

# Run the Flask development server
flask --app backend.app run --debug --host 0.0.0.0 --port 5000

# Install frontend dependencies and run the dev server
cd frontend
npm install
npm run dev

# Check frontend code and production build
npm run lint
npm run build
```

For a production deployment, do not use Flask's development server or debug mode. Configure a production WSGI server, environment-specific settings, secure CORS rules, logging, model/data versioning, and appropriate authentication and access controls.

## Roadmap

Potential next steps for the prototype include:

- Add automated data-refresh and validation workflows.
- Track source release dates, revisions, and data lineage.
- Add per-country and per-drivetrain performance breakdowns and prediction intervals.
- Improve handling of structural changes and country-specific reporting gaps.
- Add stronger API schema validation, integration tests, and error monitoring.
- Replace synthetic inventory inputs with validated dealer or supply-chain data before making operational recommendations.
- Add model monitoring and a retraining policy using a genuinely untouched future test window.
- Optimize frontend bundle size through route-level code splitting.

## Acknowledgements and attribution

This project uses data from Ember's Monthly EV Sales Data. Before publishing or redistributing the dataset or derived data, include the attribution and license notice required by the exact source release. See <https://ember-energy.org/data/monthly-ev-sales-data/>.

AutoCast AI is a prototype project for learning, demonstration, and hackathon presentation purposes. Forecasts and demo recommendations are informational and should not be treated as guaranteed outcomes or professional operational advice.
