"""Model wrapper for AutoCast AI. Loaded by Flask; wraps encoder + regressor."""
from __future__ import annotations

import joblib
import numpy as np
import pandas as pd

from .features import FEATURE_COLS, build_inference_features


class ForecastModel:
    def __init__(self, regressor, encoders: dict, log_target: bool = True):
        self.regressor = regressor
        self.encoders = encoders
        self.log_target = log_target

    def predict_series(
        self, history_df: pd.DataFrame, origin_date, horizons,
    ) -> pd.DataFrame:
        """Forecast for a single (iso3, drivetrain) series. Returns DataFrame with horizon + prediction."""
        iso3 = history_df["iso3"].iloc[0]
        drivetrain = history_df["drivetrain"].iloc[0]
        features = build_inference_features(
            history_df=history_df,
            origin_date=pd.Timestamp(origin_date),
            horizons=horizons,
            iso3=iso3,
            drivetrain=drivetrain,
            encoders=self.encoders,
        )
        X = features[FEATURE_COLS].copy()
        raw = self.regressor.predict(X)
        preds = np.expm1(raw) if self.log_target else raw
        preds = np.clip(preds, 0, None)  # registrations cannot be negative
        return pd.DataFrame({
            "horizon": features["horizon"].values,
            "prediction": preds,
        })

    def save(self, path: str) -> None:
        joblib.dump(self, path)

    @classmethod
    def load(cls, path: str) -> "ForecastModel":
        return joblib.load(path)