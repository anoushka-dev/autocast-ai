"""Rule-based, deterministic insights. No LLM, no paid APIs."""
import pandas as pd

from backend.services.forecast_service import (
    ForecastError,
    generate_forecast,
    _load_series,
)

def _change_pct(series: pd.Series, months_back: int):
    if len(series) < months_back + 1:
        return None

    recent = series.iloc[-1]
    prior = series.iloc[-(months_back + 1)]

    if pd.isna(recent) or pd.isna(prior) or prior == 0:
        return None

    return (float(recent) - float(prior)) / float(prior) * 100


def generate_insights(iso3: str, drivetrain: str) -> dict:
    history = _load_series(iso3, drivetrain)
    insights = []

    mom = _change_pct(history["registrations"], 1)
    if mom is not None:
        insights.append({
            "type": "trend",
            "severity": "info",
            "title": f"Monthly change: {mom:+.1f}%",
            "body": f"Latest month is {mom:+.1f}% vs prior month.",
        })

    yoy = _change_pct(history["registrations"], 12)
    if yoy is not None:
        insights.append({
            "type": "trend",
            "severity": "info" if yoy >= 0 else "warning",
            "title": f"Year-over-year change: {yoy:+.1f}%",
            "body": f"Latest month is {yoy:+.1f}% vs same month last year.",
        })

    # Forecast snapshot for 3, 6, 12 months
    try:
        fc = generate_forecast(iso3, drivetrain, horizons=[3, 6, 12])
        last_actual = float(history["registrations"].iloc[-1])
        for h in (3, 6, 12):
            row = next((r for r in fc["horizons"] if r["horizon"] == h), None)
            if row is None:
                continue
            delta = ((row["prediction"] - last_actual) / last_actual * 100) if last_actual > 0 else None
            body = f"Predicted {row['prediction']:,.0f} registrations for {row['target_month']}"
            if delta is not None:
                body += f" ({delta:+.1f}% vs latest actual)"
            insights.append({
                "type": "forecast",
                "severity": "info",
                "title": f"{h}-month forecast",
                "body": body + ".",
            })
    except ForecastError as e:
        insights.append({
            "type": "forecast_warning",
            "severity": "warning",
            "title": "Forecast unavailable",
            "body": str(e), 
        })

    # Seasonality (last 3 years)
    cutoff = history["date"].max() - pd.DateOffset(years=3)
    recent = history[
        (history["date"] >= cutoff)
        & history["registrations"].notna()
    ].copy()
    if len(recent) >= 12:
        recent["month"] = recent["date"].dt.month
        peak_month = int(recent.groupby("month")["registrations"].mean().idxmax())
        month_name = pd.Timestamp(2024, peak_month, 1).strftime("%B")
        insights.append({
            "type": "seasonality",
            "severity": "info",
            "title": f"Peak month: {month_name}",
            "body": f"Average registrations peak in month {peak_month} over the last 3 years.",
        })

    return {"iso3": iso3, "drivetrain": drivetrain, "insights": insights}