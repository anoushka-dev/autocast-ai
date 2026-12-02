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
    body = request.get_json(silent=True) or {}
    iso3 = body.get("iso3")
    drivetrain = body.get("drivetrain")
    horizons = body.get("horizons")
    shock_pct = body.get("shock_pct", 0.0) # NEW: Default to 0% shock

    if not iso3 or not drivetrain:
        return jsonify({"error": "iso3 and drivetrain are required"}), 400

    try:
        # We need to modify the history slightly before forecasting
        from backend.services.forecast_service import _load_series
        from backend.services.model_registry import get_model, get_metadata
        import pandas as pd

        history = _load_series(iso3, drivetrain)
        
        # Apply the "What-If" shock to the most recent month
        if shock_pct != 0.0:
            multiplier = 1.0 + (shock_pct / 100.0)
            # Modify the latest value to simulate the scenario
            history.loc[history.index[-1], "registrations"] *= multiplier

        origin = history["date"].max()
        model = get_model()
        preds = model.predict_series(history, origin, horizons)

        preds["target_month"] = preds["horizon"].apply(
            lambda h: (origin + pd.DateOffset(months=int(h))).strftime("%Y-%m")
        )

        md = get_metadata()
        return jsonify({
            "iso3": iso3,
            "drivetrain": drivetrain,
            "origin_date": origin.strftime("%Y-%m-%d"),
            "latest_observation_date": origin.strftime("%Y-%m-%d"),
            "model_version": md["model_version"],
            "shock_applied": shock_pct,
            "horizons": [
                {
                    "horizon": int(r["horizon"]),
                    "target_month": r["target_month"],
                    "prediction": round(float(r["prediction"]), 1),
                }
                for _, r in preds.iterrows()
            ],
        })
    except ForecastError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal error", "detail": str(e)}), 500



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