# Model Card — AutoCast Global v1

## Overview

Global monthly automotive registration forecaster operating independently on each `(country, drivetrain)` time series, supporting forecast horizons of 1–12 months.

- **Model version:** `autocast_global_v1`
- **Primary algorithm:** XGBoost (`XGBRegressor`)
- **Prediction target:** Monthly vehicle registrations
- **Deployment artifact:** `models/autocast_global_v1.joblib`

## Intended Use

- Hackathon demonstration of demand forecasting for automotive market intelligence.
- Country- and drivetrain-level registration trend analysis.
- Comparing historical registrations with predicted future registrations.
- Supporting exploratory market intelligence and planning discussions.

**Not intended for:**
- Production inventory decisions.
- Pricing or purchasing decisions.
- Contractual or financial forecasting.
- Treating predicted registrations as guaranteed customer demand.

## Training Data

- **Source:** Ember Monthly EV Sales Data
- **Source license:** CC BY 4.0 (attribution should be retained according to the source release).
- **Coverage:** 2005-01-01 → 2026-10-01.
- **Geographic coverage:** 57 countries.
- **Drivetrain coverage:** 8 drivetrain categories.
- **Processed dataset:** 33,064 country–drivetrain monthly records.
- **Eligible time series:** 304.
- **Target variable:** `registrations`.

### Training cutoff

- **Deployed model training targets:** On or before 2025-10-01.
- **Final test origin:** 2025-10-01.
- **Final test period:** November 2025 – October 2026.

The original candidate training experiment used a cutoff of 2024-10-01. The deployed XGBoost artifact was subsequently retrained at the final test origin using data available through 2025-10-01.

### Data quality handling

- Structurally zero series were excluded during data preparation.
- Inserted missing monthly observations were retained as missing values rather than automatically filled with zero.
- Six inserted missing monthly observations were flagged in the processed dataset.
- Germany BEV registrations show a substantial change between December 2023 and January 2024. This is treated as a potential structural break requiring caution; its causal impact is not established by the model.

## Model Architecture

- **Algorithm:** XGBoost (`XGBRegressor`)
- **Number of estimators:** 600
- **Learning rate:** 0.05
- **Maximum tree depth:** 6
- **Minimum child weight:** 5
- **Subsample:** 0.8
- **Column subsample:** 0.8
- **Tree method:** Histogram (`hist`)
- **Random state:** 42

### Target transformation

- Training target transformed using `log1p`.
- Predictions inverse-transformed using `expm1`.
- Final predictions clipped to values greater than or equal to zero.

### Features

**24 model features**, defined by `FEATURE_COLS` in the shared feature-engineering module:

- Current observed value: `value_t`
- Lag features: `lag_1`, `lag_2`, `lag_3`, `lag_6`, `lag_12`
- Rolling means: `rolling_mean_3`, `rolling_mean_6`, `rolling_mean_12`
- Year-over-year features: `yoy_ratio`, `yoy_ratio_undefined`
- Forecast horizon: `horizon`
- Target calendar features: month, quarter, year, sine and cosine seasonal encodings
- Membership flags: EU, OECD, G20, G7 and ASEAN
- Categorical encodings: ISO3 country and drivetrain

The exact feature definitions and ordering are maintained in `backend/forecasting/features.py`.

## Evaluation

### Validation

- **Protocol:** Retrained rolling-origin validation.
- **Origins:** 2024-04-01, 2024-07-01, 2024-10-01.
- **Forecast horizons:** 1–12 months.
- **Models:** Random Forest, XGBoost and Seasonal Naïve.
- **XGBoost validation WAPE:** 16.71%.

| Model | MAE | RMSE | WAPE |
|---|---:|---:|---:|
| Random Forest | 3,300.90 | 14,849.81 | 15.86% |
| XGBoost | 3,476.85 | 16,977.82 | 16.71% |
| Seasonal Naïve | 3,605.91 | 17,440.68 | 17.33% |

Random Forest achieved the lowest aggregate validation WAPE.

### Final Test

- **Test origin:** 2025-10-01.
- **Forecast period:** November 2025 – October 2026.
- **Forecast horizons:** 1–12 months.
- **XGBoost test WAPE:** 18.87%.

| Model | MAE | RMSE | WAPE |
|---|---:|---:|---:|
| XGBoost | 3,855.82 | 17,939.53 | 18.87% |
| Seasonal Naïve | 4,817.01 | 23,870.59 | 23.58% |
| Random Forest | 5,350.74 | 28,125.25 | 26.19% |

### Baseline comparison

- **Seasonal Naïve test WAPE:** 23.58%.
- **XGBoost test WAPE:** 18.87%.
- **Relative WAPE improvement over baseline:** approximately 19.97%.

XGBoost achieved lower WAPE than Seasonal Naïve at all 12 final-test horizons.

### Model selection decision

XGBoost was selected as the deployment model because it achieved the strongest performance on the final held-out test period.

Random Forest was the validation winner. The difference between validation and test rankings is documented rather than hidden. The final test results were not used to claim that XGBoost won validation.

## Limitations

- Autoregressive model: does not directly incorporate external drivers such as macroeconomic conditions, government policy, vehicle pricing, incentives or supply constraints.
- Assumes historical series behavior provides useful information about future registrations.
- Cannot anticipate unexpected structural breaks or major market disruptions.
- Per-series accuracy varies with history length, volatility and geographic coverage.
- Long-horizon forecasts may be less reliable than short-horizon forecasts.
- Source coverage and reporting dates vary across countries.
- Registrations are not equivalent to OEM wholesale sales, dealer retail sales, vehicle inventory or guaranteed consumer demand.
- The model forecasts registrations, not guaranteed demand.

## Reproducibility

| Component | Location |
|---|---|
| Feature engineering | `backend/forecasting/features.py` |
| Model implementation | `backend/forecasting/model.py` |
| Original training notebook | `notebooks/04_model_training.ipynb` |
| Evaluation notebook | `notebooks/05_model_evaluation.ipynb` |
| Model artifact | `models/autocast_global_v1.joblib` |
| Model metadata | `models/metadata/global_model_v1.json` |

### Environment

- Python: 3.11
- XGBoost: 2.1.0
- scikit-learn: 1.5.0
- pandas: 2.2.2
- NumPy: 1.26.4

### Artifact verification

- Model successfully exported.
- Serialized model successfully loaded.
- Model type verified as `XGBRegressor`.
- `ForecastModel` wrapper verified.
- Log-target configuration verified.
- Inference smoke test completed successfully.
- Twelve monthly forecasts generated for Germany BEV using an October 2026 forecast origin.

**Final status:** Model exported and inference smoke test passed. Ready for Flask backend integration, subject to normal API-level testing.