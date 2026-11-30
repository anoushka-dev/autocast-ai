from flask import Blueprint, jsonify, request

from backend.services.forecast_service import (
    ForecastError, generate_forecast, _load_series,
)
from backend.services.model_registry import get_metadata

forecast_bp = Blueprint("forecast", __name__)


@forecast_bp.route("/api/forecast/models", methods=["GET"])
def list_models():
    md = get_metadata()
    return jsonify([{
        "model_version": md["model_version"],
        "algorithm": md["algorithm"],
        "supported_horizons": md["supported_horizons"],
        "validation_WAPE": md["validation_metrics"]["WAPE"],
        "test_WAPE": md["test_metrics"]["WAPE"],
    }])


@forecast_bp.route("/api/forecast/metrics", methods=["GET"])
def metrics():
    md = get_metadata()
    return jsonify({
        "model_version": md["model_version"],
        "algorithm": md["algorithm"],
        "validation": md["validation_metrics"],
        "test": md["test_metrics"],
        "supported_horizons": md["supported_horizons"],
    })



@forecast_bp.route("/api/forecast/generate", methods=["POST"])
def generate():
    body = request.get_json(silent=True)

    if not isinstance(body, dict):
        return jsonify({"error": "A valid JSON object is required"}), 400

    iso3 = body.get("iso3")
    drivetrain = body.get("drivetrain")
    horizons = body.get("horizons")

    if not isinstance(iso3, str) or not iso3.strip():
        return jsonify({"error": "iso3 is required"}), 400

    if not isinstance(drivetrain, str) or not drivetrain.strip():
        return jsonify({"error": "drivetrain is required"}), 400

    try:
        result = generate_forecast(
            iso3.strip().upper(),
            drivetrain.strip(),
            horizons=horizons,
        )
        return jsonify(result)

    except ForecastError as e:
        return jsonify({"error": str(e)}), 400

    except Exception:
        return jsonify({"error": "Internal server error"}), 500



@forecast_bp.route("/api/forecast/history", methods=["GET"])
def history():
    iso3 = request.args.get("iso3")
    drivetrain = request.args.get("drivetrain")
    if not iso3 or not drivetrain:
        return jsonify({"error": "iso3 and drivetrain required"}), 400
    try:
        df = _load_series(iso3, drivetrain)
        return jsonify([
            {"date": r.date.strftime("%Y-%m-%d"), "registrations": float(r.registrations)}
            for r in df.itertuples()
        ])
    except ForecastError as e:
        return jsonify({"error": str(e)}), 404