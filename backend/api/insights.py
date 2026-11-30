from flask import Blueprint, jsonify, request

from backend.services.insights_service import generate_insights

insights_bp = Blueprint("insights", __name__)


@insights_bp.route("/api/insights", methods=["GET"])
def insights():
    iso3 = request.args.get("iso3")
    drivetrain = request.args.get("drivetrain")
    if not iso3 or not drivetrain:
        return jsonify({"error": "iso3 and drivetrain required"}), 400
    try:
        return jsonify(generate_insights(iso3, drivetrain))
    except Exception as e:
        return jsonify({"error": str(e)}), 500