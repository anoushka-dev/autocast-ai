"""Synthetic demo inventory. Every response labels itself as synthetic."""
from backend.database.db import SessionLocal
from backend.database.models import InventoryDemo
from backend.services.forecast_service import (
    ForecastError,
    generate_forecast,
    _load_series,
)

DISCLAIMER = "Synthetic demo inventory — not real dealer stock."


def _get_record(iso3: str, drivetrain: str):
    session = SessionLocal()
    try:
        return (
            session.query(InventoryDemo)
            .filter(InventoryDemo.iso3 == iso3, InventoryDemo.drivetrain == drivetrain)
            .first()
        )
    finally:
        session.close()


def compute_recommendation(iso3: str, drivetrain: str, coverage_months: int = 3):
    inv = _get_record(iso3, drivetrain)
    if inv is None:
        return None

    
    if not isinstance(coverage_months, int) or isinstance(coverage_months, bool):
        raise ValueError("coverage_months must be an integer")

    if not 1 <= coverage_months <= 12:
        raise ValueError("coverage_months must be between 1 and 12")

    history = _load_series(iso3, drivetrain)

    recent = history["registrations"].tail(6)

    if len(recent) < 6 or recent.isna().any():
        raise ForecastError(
            "Insufficient valid registration data for inventory calculation."
        )

    avg_monthly = float(recent.mean())

    if avg_monthly <= 0:
        return None


    fc = generate_forecast(iso3, drivetrain, horizons=list(range(1, coverage_months + 1)))
    forecast_demand = sum(h["prediction"] for h in fc["horizons"])

    months_coverage = inv.current_stock / avg_monthly
    lead_demand = avg_monthly * (inv.lead_time_days / 30.0)
    reorder_point = lead_demand + inv.safety_stock
    recommended = max(0.0, forecast_demand - inv.current_stock + inv.safety_stock)

    alerts = []
    if months_coverage < 1:
        alerts.append({"type": "stockout", "severity": "critical",
                       "message": f"Under 1 month of coverage ({months_coverage:.1f})."})
    elif months_coverage < 2:
        alerts.append({"type": "stockout", "severity": "warning",
                       "message": f"Less than 2 months of coverage ({months_coverage:.1f})."})
    if months_coverage > 6:
        alerts.append({"type": "excess", "severity": "warning",
                       "message": f"Over 6 months of coverage ({months_coverage:.1f})."})

    return {
        "iso3": iso3,
        "drivetrain": drivetrain,
        "is_synthetic": True,
        "disclaimer": DISCLAIMER,
        "current_stock": int(inv.current_stock),
        "avg_monthly_demand": round(avg_monthly, 1),
        "months_of_coverage": round(months_coverage, 2),
        "lead_time_days": int(inv.lead_time_days),
        "safety_stock": int(inv.safety_stock),
        "forecast_demand_next_window": round(forecast_demand, 1),
        "coverage_months_used": coverage_months,
        "reorder_point": round(reorder_point, 1),
        "recommended_reorder_qty": round(recommended, 1),
        "alerts": alerts,
    }


def list_inventory(limit: int = 100):
    session = SessionLocal()
    try:
        rows = session.query(InventoryDemo).limit(limit).all()
        return [
            {"iso3": r.iso3, "drivetrain": r.drivetrain, "current_stock": int(r.current_stock)}
            for r in rows
        ]
    finally:
        session.close()