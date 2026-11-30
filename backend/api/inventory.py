from flask import Blueprint, jsonify, request
from backend.services.forecast_service import ForecastError
from backend.services.inventory_service import (
    DISCLAIMER, compute_recommendation, list_inventory,
)

inventory_bp = Blueprint("inventory", __name__)


@inventory_bp.route("/api/inventory", methods=["GET"])
def inventory_list():
    return jsonify({"disclaimer": DISCLAIMER, "items": list_inventory()})


@inventory_bp.route("/api/inventory/recommend", methods=["POST"])

@inventory_bp.route("/api/inventory/recommend", methods=["POST"])
def inventory_recommend():
    body = request.get_json(silent=True)

    if not isinstance(body, dict):
        return jsonify({"error": "A valid JSON object is required"}), 400

    iso3 = body.get("iso3")
    drivetrain = body.get("drivetrain")

    if not isinstance(iso3, str) or not iso3.strip():
        return jsonify({"error": "iso3 is required"}), 400

    if not isinstance(drivetrain, str) or not drivetrain.strip():
        return jsonify({"error": "drivetrain is required"}), 400

    try:
        raw_coverage = body.get("coverage_months", 3)

        if isinstance(raw_coverage, bool):
            raise ValueError

        coverage = int(raw_coverage)

        if str(raw_coverage).strip() != str(coverage):
            raise ValueError

        if not 1 <= coverage <= 12:
            raise ValueError

        rec = compute_recommendation(
            iso3.strip().upper(),
            drivetrain.strip(),
            coverage_months=coverage,
        )

        if rec is None:
            return jsonify({
                "error": "No usable inventory recommendation for this series"
            }), 404

        return jsonify(rec)

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except ForecastError as e:
        return jsonify({"error": str(e)}), 400

    except Exception:
        return jsonify({"error": "Internal server error"}), 500
