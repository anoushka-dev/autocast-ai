"""Shared feature engineering for AutoCast AI.

Both training (notebook 04) and inference (Flask) call these functions.
Do NOT reimplement lag logic anywhere else.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

EV_DRIVETRAINS = ["Battery electric", "Plug-in hybrid"]

# Series need at least this many months of history INCLUDING the origin month
# so that lag_12 is available.
MIN_HISTORY_MONTHS = 13

# The exact feature list the model will see. Frozen per artifact version.
FEATURE_COLS = [
    "horizon",
    "value_t", "lag_1", "lag_2", "lag_3", "lag_6", "lag_12",
    "rolling_mean_3", "rolling_mean_6", "rolling_mean_12",
    "yoy_ratio",
    "yoy_ratio_undefined",
    "target_month", "target_quarter", "target_year",
    "month_sin", "month_cos",
    "is_eu", "is_oecd", "is_g20", "is_g7", "is_asean",
    "iso3_enc", "drivetrain_enc",
]

CATEGORICAL_COLS = ["iso3_enc", "drivetrain_enc"]

# Structural breaks to exclude from training targets (documented in data_quality.md)
STRUCTURAL_BREAK_EXCLUSIONS = {
    ("DEU", "Battery electric"): [
        pd.Timestamp("2023-12-01"),  # pull-forward
        pd.Timestamp("2024-01-01"),  # collapse
    ],
}


def _compute_features(
    regs_history: np.ndarray,
    origin_date: pd.Timestamp,
    horizon: int,
    iso3: str,
    drivetrain: str,
    meta: pd.Series,
    iso3_code: int,
    drivetrain_code: int,
) -> dict:
    """Compute one feature row. regs_history is ordered oldest→newest, ending at origin_date."""
    n = len(regs_history)

    def lag(k: int) -> float:
        idx = n - 1 - k
        return float(regs_history[idx]) if idx >= 0 else np.nan

    value_t = float(regs_history[-1])
    lag_1 = lag(1)
    lag_2 = lag(2)
    lag_3 = lag(3)
    lag_6 = lag(6)
    lag_12 = lag(12)

    yoy_ratio_undefined = int(lag_12 <= 0)
    yoy_ratio = value_t / lag_12 if lag_12 > 0 else np.nan

    def rm(w: int) -> float:
        start = max(0, n - w)
        window = regs_history[start:]
        return float(np.mean(window)) if len(window) > 0 else np.nan

    # Target calendar features (origin + horizon)
    months_ahead = origin_date.month - 1 + horizon
    target_month = (months_ahead % 12) + 1
    target_year = origin_date.year + (months_ahead // 12)
    target_quarter = (target_month - 1) // 3 + 1

    return {
        "iso3": iso3,
        "drivetrain": drivetrain,
        "origin_date": origin_date,
        "horizon": horizon,
        "value_t": value_t,
        "lag_1": lag_1, "lag_2": lag_2, "lag_3": lag_3,
        "lag_6": lag_6, "lag_12": lag_12,
        "rolling_mean_3": rm(3),
        "rolling_mean_6": rm(6),
        "rolling_mean_12": rm(12),
        "yoy_ratio": yoy_ratio,
        "yoy_ratio_undefined": yoy_ratio_undefined,
        "target_month": target_month,
        "target_quarter": target_quarter,
        "target_year": target_year,
        "month_sin": np.sin(2 * np.pi * target_month / 12),
        "month_cos": np.cos(2 * np.pi * target_month / 12),
        "is_eu": bool(meta["is_eu"]),
        "is_oecd": bool(meta["is_oecd"]),
        "is_g20": bool(meta["is_g20"]),
        "is_g7": bool(meta["is_g7"]),
        "is_asean": bool(meta["is_asean"]),
        "iso3_enc": iso3_code,
        "drivetrain_enc": drivetrain_code,
    }


def build_encoders(df: pd.DataFrame) -> dict:
    """Stable ordinal encoders for iso3 and drivetrain. Save these in the artifact."""
    iso3_values = sorted(df["iso3"].unique().tolist())
    drivetrain_values = sorted(df["drivetrain"].unique().tolist())
    return {
        "iso3": {v: i for i, v in enumerate(iso3_values)},
        "drivetrain": {v: i for i, v in enumerate(drivetrain_values)},
    }


def build_training_matrix(
    df: pd.DataFrame,
    horizons=range(1, 13),
    encoders: dict | None = None,
    target_cutoff: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Bulk training matrix: one row per (series, origin_date, horizon).

    Args:
        df: registrations.parquet content
        horizons: iterable of h values (1..12)
        encoders: from build_encoders(); if None, built from df
        target_cutoff: only include rows whose target_date <= cutoff
    """
    if encoders is None:
        encoders = build_encoders(df)
    iso3_map = encoders["iso3"]
    dt_map = encoders["drivetrain"]

    df = df.sort_values(["iso3", "drivetrain", "date"]).reset_index(drop=True)
    records: list[dict] = []

    for (iso3, drivetrain), group in df.groupby(["iso3", "drivetrain"], sort=False):
        group = group.sort_values("date").reset_index(drop=True)
        n = len(group)
        if n < MIN_HISTORY_MONTHS:
            continue

        dates = group["date"].values
        regs = group["registrations"].values
        iso3_code = iso3_map.get(iso3, -1)
        dt_code = dt_map.get(drivetrain, -1)

        # origin index i must satisfy: i >= MIN_HISTORY_MONTHS - 1
        for i in range(MIN_HISTORY_MONTHS - 1, n):
            origin_date = pd.Timestamp(dates[i])
            meta = group.iloc[i]

            for h in horizons:
                target_idx = i + h
                if target_idx >= n:
                    continue
                target_date = pd.Timestamp(dates[target_idx])
                if target_cutoff is not None and target_date > target_cutoff:
                    continue

                # Skip documented structural breaks for training
                exclusions = STRUCTURAL_BREAK_EXCLUSIONS.get((iso3, drivetrain), [])
                if target_date in exclusions:
                    continue

                row = _compute_features(
                    regs[: i + 1], origin_date, h, iso3, drivetrain,
                    meta, iso3_code, dt_code,
                )
                row["target"] = float(regs[target_idx])
                row["target_date"] = target_date
                records.append(row)

    return pd.DataFrame(records)


def build_inference_features(
    history_df: pd.DataFrame,
    origin_date: pd.Timestamp,
    horizons,
    iso3: str,
    drivetrain: str,
    encoders: dict,
) -> pd.DataFrame:
    """Single-series feature rows for h=1..max(horizons).

    history_df must contain data up to and including origin_date for this series.
    """
    origin_date = pd.Timestamp(origin_date)
    group = history_df[
        (history_df["iso3"] == iso3) & (history_df["drivetrain"] == drivetrain)
    ].sort_values("date")
    group = group[group["date"] <= origin_date].reset_index(drop=True)

    if len(group) < MIN_HISTORY_MONTHS:
        raise ValueError(
            f"Insufficient history for {iso3}/{drivetrain}: "
            f"{len(group)} months (need {MIN_HISTORY_MONTHS})"
        )
    if group["date"].iloc[-1] != origin_date:
        raise ValueError(
            f"Origin date {origin_date.date()} not present for {iso3}/{drivetrain}; "
            f"latest available is {group['date'].iloc[-1].date()}"
        )

    iso3_code = encoders["iso3"].get(iso3, -1)
    dt_code = encoders["drivetrain"].get(drivetrain, -1)
    if iso3_code == -1 or dt_code == -1:
        raise ValueError(f"Unknown iso3={iso3} or drivetrain={drivetrain}")

    regs = group["registrations"].values
    meta = group.iloc[-1]

    rows = [
        _compute_features(regs, origin_date, h, iso3, drivetrain, meta, iso3_code, dt_code)
        for h in horizons
    ]
    return pd.DataFrame(rows)