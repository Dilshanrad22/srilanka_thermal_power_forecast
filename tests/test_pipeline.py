"""Run after prepare.py and train.py:  python -m pytest -q"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from features import TARGET, build_features  # noqa: E402


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(ROOT / "data" / "processed" / "daily_generation.csv",
                       parse_dates=["date"])


def test_dates_are_continuous_and_unique(df):
    assert not df["date"].duplicated().any()
    assert (df["date"].diff().dropna() == pd.Timedelta(days=1)).all()


def test_no_missing_values(df):
    assert not df.isna().any().any()


def test_oil_matches_raw_exports(df):
    raw = pd.concat([pd.read_csv(p, na_values=["Data N/A"])
                     for p in sorted((ROOT / "data" / "raw").glob("pucsl_daily_*.csv"))])
    oil = raw.filter(like="Oil (").sum(axis=1)
    assert np.allclose(oil.to_numpy(), df[TARGET].to_numpy(), atol=0.01)


def test_features_do_not_use_the_target_day_or_later(df):
    day = 400
    changed = df.copy()
    numeric = changed.columns.drop("date")
    changed.loc[day:, numeric] = 999.0
    pd.testing.assert_series_equal(build_features(df).iloc[day],
                                   build_features(changed).iloc[day])


def test_saved_model_predicts_sensible_values(df):
    bundle = joblib.load(ROOT / "models" / "model.joblib")
    X = build_features(df).dropna()[bundle["features"]]
    pred = bundle["model"].predict(X)
    assert np.isfinite(pred).all()
    assert pred.min() >= 0 and pred.max() < 40


def test_selected_model_beats_previous_day_baseline():
    results = pd.read_csv(ROOT / "reports" / "model_comparison.csv", index_col=0)
    name = joblib.load(ROOT / "models" / "model.joblib")["name"]
    assert results.loc[name, "MAE"] < results.loc["Previous day", "MAE"]
