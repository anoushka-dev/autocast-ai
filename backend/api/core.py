from flask import Blueprint, jsonify
from sqlalchemy import func

from backend.database.db import SessionLocal
from backend.database.models import Country, Drivetrain, HistoricalRegistration
from backend.services.model_registry import get_model, get_metadata

core_bp = Blueprint("core", __name__)


@core_bp.route("/api/health", methods=["GET"])
def health():
    model_ok = False
    md = {}
    try:
        get_model()
        md = get_metadata()
        model_ok = True
    except Exception:
        pass
    session = SessionLocal()
    try:
        n = session.query(HistoricalRegistration).count()
    finally:
        session.close()
    return jsonify({
        "status": "ok" if model_ok else "degraded",
        "model_loaded": model_ok,
        "model_version": md.get("model_version"),
        "registrations_rows": n,
    })


@core_bp.route("/api/dashboard/summary", methods=["GET"])
def dashboard_summary():
    session = SessionLocal()
    try:
        total = session.query(func.sum(HistoricalRegistration.registrations)).scalar() or 0
        n_countries = session.query(func.count(func.distinct(HistoricalRegistration.iso3))).scalar()
        n_drivetrains = session.query(func.count(Drivetrain.name)).scalar()
        latest = session.query(func.max(HistoricalRegistration.date)).scalar()
        earliest = session.query(func.min(HistoricalRegistration.date)).scalar()
    finally:
        session.close()
    md = get_metadata()
    return jsonify({
        "total_registrations": int(total),
        "country_count": n_countries,
        "drivetrain_count": n_drivetrains,
        "earliest_observation": str(earliest) if earliest else None,
        "latest_observation": str(latest) if latest else None,
        "model_version": md["model_version"],
        "algorithm": md["algorithm"],
        "test_WAPE": md["test_metrics"]["WAPE"],
    })


@core_bp.route("/api/data/quality", methods=["GET"])
def data_quality():
    session = SessionLocal()
    try:
        countries = session.query(Country).all()
        drivetrains = [d.name for d in session.query(Drivetrain).all()]
        return jsonify({
            "source": "Ember Monthly EV Sales, CC BY 4.0",
            "country_count": len(countries),
            "countries": [
                {"iso3": c.iso3, "area": c.area,
                 "first_date": str(c.first_date), "last_date": str(c.last_date)}
                for c in countries
            ],
            "drivetrains": drivetrains,
            "model_metadata": get_metadata(),
        })
    finally:
        session.close()