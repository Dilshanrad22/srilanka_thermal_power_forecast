# Sri Lanka Thermal Power Forecast

Forecasting next-day thermal oil electricity generation (GWh) in Sri Lanka.

## Data
Source: PUCSL Electricity Dispatch Data, https://gendata.pucsl.gov.lk
Period: daily records from 1 January 2025.

## Planned approach
- Baselines: previous-day value, Linear Regression
- Models: LightGBM and CatBoost, tuned with time-series cross-validation
- Metrics: MAE, RMSE, R²
- App: Streamlit

## Project structure
    data/raw/        files exported from PUCSL
    data/processed/  cleaned dataset
    src/             data preparation and training
    app/             Streamlit application
    models/          saved model

## Setup
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
