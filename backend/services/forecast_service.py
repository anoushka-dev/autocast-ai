
"""Forecast business logic. Wraps the model with validation and serialization."""

import pandas as pd

from backend.database.db import SessionLocal
from backend.database.models import HistoricalRegistration, Country
from backend.services.model_registry import get_model, get_metadata
from backend.forecasting.features import MIN_HISTORY_MONTHS


class ForecastError(Exception):
    pass


def _load_series(iso3: str, drivetrain: str) -> pd.DataFrame:
    session = SessionLocal()

    try:
        rows = (
            session.query(
                HistoricalRegistration.date,
                HistoricalRegistration.registrations,
                HistoricalRegistration.was_missing,
                Country.is_eu,
                Country.is_oecd,
                Country.is_g20,
                Country.is_g7,
                Country.is_asean,
            )
            .join(
                Country,
                Country.iso3 == HistoricalRegistration.iso3
            )
            .filter(
                HistoricalRegistration.iso3 == iso3,
                HistoricalRegistration.drivetrain == drivetrain,
            )
            .order_by(HistoricalRegistration.date)
            .all()
        )
    finally:
        session.close()

    if not rows:
        raise ForecastError(
            f"No historical data for {iso3}/{drivetrain}"
        )

    columns = [
        "date",
        "registrations",
        "was_missing",
        "is_eu",
        "is_oecd",
        "is_g20",
        "is_g7",
        "is_asean",
    ]

    df = pd.DataFrame(rows, columns=columns)

    df["date"] = pd.to_datetime(df["date"])

    # Convert database membership values to booleans.
    membership_cols = [
        "is_eu",
        "is_oecd",
        "is_g20",
        "is_g7",
        "is_asean",
    ]

    for col in membership_cols:
        df[col] = df[col].fillna(False).astype(bool)

    df["iso3"] = iso3
    df["drivetrain"] = drivetrain

    return df


def _validate_history(history: pd.DataFrame) -> None:
    if len(history) < MIN_HISTORY_MONTHS:
        raise ForecastError(
            f"Insufficient history: {len(history)} months available; "
            f"{MIN_HISTORY_MONTHS} required."
        )

    recent = history.tail(MIN_HISTORY_MONTHS)

    # Require consecutive calendar months.
    expected_dates = pd.date_range(
        end=recent["date"].iloc[-1],
        periods=MIN_HISTORY_MONTHS,
        freq="MS",
    )

    actual_dates = pd.DatetimeIndex(recent["date"])

    if not actual_dates.equals(expected_dates):
        raise ForecastError(
            "Historical data contains missing calendar months. "
            "Forecasting is unavailable for this series."
        )

    # Do not silently turn missing observations into zero.
    if recent["registrations"].isna().any():
        raise ForecastError(
            "Recent history contains missing registration values. "
            "Forecasting is unavailable until these observations are handled."
        )

    if recent["was_missing"].any():
        raise ForecastError(
            "Recent history contains inserted missing months. "
            "Forecasting is unavailable for this series."
        )


def generate_forecast(
    iso3: str,
    drivetrain: str,
    horizons=None
) -> dict:

    if horizons is None:
        horizons = list(range(1, 13))

    if isinstance(horizons, int):
        horizons = [horizons]

    if not isinstance(horizons, (list, tuple)):
        raise ForecastError(
            "horizons must be an integer or a list of integers"
        )

    try:
        if any(
            isinstance(h, bool) or not str(h).isdigit()
            for h in horizons
        ):
            raise ValueError

        horizons = sorted(set(int(h) for h in horizons))

    except (TypeError, ValueError):
        raise ForecastError("horizons must contain integers")

    if not horizons or min(horizons) < 1 or max(horizons) > 12:
        raise ForecastError("horizons must be within 1..12")

    history = _load_series(iso3, drivetrain)

    _validate_history(history)

    origin = history["date"].max()

    model = get_model()

    try:
        preds = model.predict_series(
            history_df=history,
            origin_date=origin,
            horizons=horizons,
        )
    except ValueError as e:
        raise ForecastError(str(e))

    preds["target_month"] = preds["horizon"].apply(
        lambda h: (
            origin + pd.DateOffset(months=int(h))
        ).strftime("%Y-%m")
    )

    md = get_metadata()

    return {
        "iso3": iso3,
        "drivetrain": drivetrain,
        "origin_date": origin.strftime("%Y-%m-%d"),
        "latest_observation_date": origin.strftime("%Y-%m-%d"),
        "model_version": md["model_version"],
        "horizons": [
            {
                "horizon": int(r["horizon"]),
                "target_month": r["target_month"],
                "prediction": round(float(r["prediction"]), 1),
            }
            for _, r in preds.iterrows()
        ],
    }
