"""Baselines, tuned boosting models and an honest hold-out comparison."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor
from sklearn.ensemble import VotingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit, cross_val_score

from delta import DeltaRegressor
from features import TARGET, build_features

ROOT = Path(__file__).resolve().parents[1]
TEST_DAYS = 90
SEED = 42


def scores(y, pred):
    return {"MAE": mean_absolute_error(y, pred),
            "RMSE": mean_squared_error(y, pred) ** 0.5,
            "R2": r2_score(y, pred)}


def main():
    df = pd.read_csv(ROOT / "data" / "processed" / "daily_generation.csv",
                     parse_dates=["date"])
    X = build_features(df)
    keep = X.notna().all(axis=1)
    X, y, dates = X[keep], df.loc[keep, TARGET], df.loc[keep, "date"]
    X_train, X_test = X.iloc[:-TEST_DAYS], X.iloc[-TEST_DAYS:]
    y_train, y_test = y.iloc[:-TEST_DAYS], y.iloc[-TEST_DAYS:]
    cv = TimeSeriesSplit(n_splits=5, test_size=60)
    metric = "neg_mean_absolute_error"

    searches = {
        "LightGBM": RandomizedSearchCV(
            DeltaRegressor(LGBMRegressor(random_state=SEED, verbose=-1, n_jobs=1,
                                         subsample_freq=1)),
            {"estimator__n_estimators": [100, 200, 400, 800], "estimator__learning_rate": [0.01, 0.02, 0.05, 0.1],
             "estimator__num_leaves": [7, 15, 31], "estimator__min_child_samples": [5, 10, 20, 40],
             "estimator__subsample": [0.7, 0.85, 1.0], "estimator__colsample_bytree": [0.5, 0.7, 1.0],
             "estimator__reg_lambda": [0, 1, 5]},
            n_iter=40, cv=cv, scoring=metric, random_state=SEED, n_jobs=-1),
        "CatBoost": RandomizedSearchCV(
            DeltaRegressor(CatBoostRegressor(random_seed=SEED, verbose=0, thread_count=1,
                                             loss_function="MAE", allow_writing_files=False)),
            {"estimator__iterations": [200, 400, 800], "estimator__learning_rate": [0.01, 0.03, 0.08],
             "estimator__depth": [3, 4, 6], "estimator__l2_leaf_reg": [1, 3, 9]},
            n_iter=25, cv=cv, scoring=metric, random_state=SEED, n_jobs=-1),
    }

    models = {"Linear Regression": LinearRegression()}
    params = {}
    for name, search in searches.items():
        search.fit(X_train, y_train)
        models[name] = search.best_estimator_
        params[name] = search.best_params_
    models["Voting ensemble"] = VotingRegressor(
        [("lgbm", models["LightGBM"]), ("cat", models["CatBoost"])])

    rows = {}
    persistence = X[f"{TARGET}_lag1"]
    rows["Previous day"] = {
        "CV_MAE": np.mean([mean_absolute_error(y_train.iloc[v], persistence.iloc[v])
                           for _, v in cv.split(X_train)]),
        **scores(y_test, persistence.iloc[-TEST_DAYS:])}
    for name, model in models.items():
        cv_mae = -cross_val_score(model, X_train, y_train, cv=cv, scoring=metric).mean()
        model.fit(X_train, y_train)
        rows[name] = {"CV_MAE": cv_mae, **scores(y_test, model.predict(X_test))}

    results = pd.DataFrame(rows).T.round(3)
    print(results)
    # choose among the boosting models on cross-validation, never on the test set
    best = results.loc[["LightGBM", "CatBoost", "Voting ensemble"], "CV_MAE"].idxmin()
    print("Selected model:", best)
    print("Test period:", dates.iloc[-TEST_DAYS].date(), "to", dates.iloc[-1].date())

    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "models").mkdir(exist_ok=True)
    results.to_csv(ROOT / "reports" / "model_comparison.csv")
    (ROOT / "reports" / "best_params.json").write_text(json.dumps(params, indent=2))
    joblib.dump({"model": models[best], "name": best, "features": list(X.columns)},
                ROOT / "models" / "model.joblib")


if __name__ == "__main__":
    main()
