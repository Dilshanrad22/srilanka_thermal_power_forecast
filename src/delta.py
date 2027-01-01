"""Wrapper that learns the change from yesterday instead of the raw level."""
from sklearn.base import BaseEstimator, RegressorMixin, clone


class DeltaRegressor(RegressorMixin, BaseEstimator):
    def __init__(self, estimator=None, base="thermal_oil_lag1"):
        self.estimator = estimator
        self.base = base

    def fit(self, X, y):
        self.estimator_ = clone(self.estimator).fit(X, y - X[self.base])
        return self

    def predict(self, X):
        return (self.estimator_.predict(X) + X[self.base].to_numpy()).clip(min=0)
