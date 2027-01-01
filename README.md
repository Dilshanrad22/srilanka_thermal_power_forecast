# Sri Lanka Thermal Power Forecast

Forecasting next-day thermal oil electricity generation (GWh) in Sri Lanka.

## Dataset
[Clean dataset](data/processed/daily_generation.csv) and [data card](data/DATA_CARD.md).
Source: PUCSL Electricity Dispatch Data, https://gendata.pucsl.gov.lk

## Method
- Features use only information up to the previous day.
- Boosting models learn the change from the previous day's value.
- Tuning: randomized search with 5-fold time-series cross-validation.
- The final model is chosen by cross-validation MAE. The last 90 days are a hold-out test set.

## Results (test: 30 September to 28 December 2026)
| Model | CV MAE | Test MAE | Test RMSE | Test R² |
| --- | --- | --- | --- | --- |
| Previous day | 2.007 | 1.574 | 2.255 | 0.566 |
| Linear Regression | 1.546 | 1.848 | 2.291 | 0.552 |
| LightGBM (selected) | 1.495 | 1.187 | 1.839 | 0.712 |
| CatBoost | 1.513 | 1.298 | 1.872 | 0.701 |
| Voting ensemble | 1.495 | 1.205 | 1.832 | 0.714 |

An earlier version predicted the level directly. Its cross-validation MAE was worse
than Linear Regression, so the target was changed to the day-to-day difference.

## Run
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python src/prepare.py
    python src/eda.py
    python src/train.py

Optional rainfall features (data from https://open-meteo.com): run
`python src/fetch_weather.py` before `prepare.py`. The results above do not use rainfall.
