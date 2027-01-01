"""Features for day t use only information available up to day t-1."""
import pandas as pd

TARGET = "thermal_oil"


def build_features(df):
    sources = [c for c in df.columns if c != "date" and not c.startswith("rain_")]
    demand = df[sources].sum(axis=1)
    X = {}
    for col in sources:
        X[f"{col}_lag1"] = df[col].shift(1)
        X[f"{col}_mean7"] = df[col].shift(1).rolling(7).mean()
    for lag in (2, 3, 7, 14):
        X[f"{TARGET}_lag{lag}"] = df[TARGET].shift(lag)
    X["demand_lag1"] = demand.shift(1)
    X["demand_lag7"] = demand.shift(7)
    for col in [c for c in df.columns if c.startswith("rain_")]:
        past = df[col].shift(1)
        X[f"{col}_lag1"] = past
        X[f"{col}_sum7"] = past.rolling(7).sum()
        X[f"{col}_sum30"] = past.rolling(30).sum()
    X["day_of_week"] = df["date"].dt.dayofweek
    X["month"] = df["date"].dt.month
    return pd.DataFrame(X)
