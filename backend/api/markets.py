from flask import Blueprint, jsonify, request
from sqlalchemy import func

from backend.database.db import SessionLocal
from backend.database.models import Country, Drivetrain, HistoricalRegistration

markets_bp = Blueprint("markets", __name__)


@markets_bp.route("/api/markets/countries", methods=["GET"])
def list_countries():
    session = SessionLocal()
    try:
        rows = session.query(Country).order_by(Country.area).all()
        return jsonify([
            {"iso3": c.iso3, "area": c.area, "continent": c.continent,
             "ember_region": c.ember_region,
             "first_date": str(c.first_date), "last_date": str(c.last_date)}
            for c in rows
        ])
    finally:
        session.close()


@markets_bp.route("/api/markets/drivetrains", methods=["GET"])
def list_drivetrains():
    session = SessionLocal()
    try:
        return jsonify([d.name for d in session.query(Drivetrain).order_by(Drivetrain.name).all()])
    finally:
        session.close()


@markets_bp.route("/api/markets/trends", methods=["GET"])
def trends():
    iso3 = request.args.get("iso3")
    drivetrain = request.args.get("drivetrain")
    session = SessionLocal()
    try:
        q = session.query(
            HistoricalRegistration.date,
            func.sum(HistoricalRegistration.registrations).label("value"),
        )
        if iso3:
            q = q.filter(HistoricalRegistration.iso3 == iso3)
        if drivetrain:
            q = q.filter(HistoricalRegistration.drivetrain == drivetrain)
        q = q.group_by(HistoricalRegistration.date).order_by(HistoricalRegistration.date)
        return jsonify([
            {"date": str(r.date), "registrations": float(r.value)} for r in q.all()
        ])
    finally:
        session.close()


@markets_bp.route("/api/markets/comparison", methods=["GET"])
def comparison():
    iso3_list = request.args.getlist("iso3")
    if not iso3_list:
        return jsonify({"error": "Provide iso3 at least once, e.g. ?iso3=DEU&iso3=FRA"}), 400
    session = SessionLocal()
    try:
        rows = (
            session.query(
                HistoricalRegistration.iso3,
                func.sum(HistoricalRegistration.registrations).label("total"),
            )
            .filter(HistoricalRegistration.iso3.in_(iso3_list))
            .group_by(HistoricalRegistration.iso3)
            .all()
        )
        return jsonify([
            {"iso3": r.iso3, "total_registrations": float(r.total)} for r in rows
        ])
    finally:
        session.close()