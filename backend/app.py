"""Flask app factory for AutoCast AI."""
from flask import Flask, jsonify
from flask_cors import CORS

from backend.api import ALL_BLUEPRINTS
from backend.services.model_registry import get_model, get_metadata


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)

    for bp in ALL_BLUEPRINTS:
        app.register_blueprint(bp)

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(405)
    def not_allowed(_):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal(_):
        return jsonify({"error": "Internal server error"}), 500

    # Warm up model at boot
    try:
        get_model()
        md = get_metadata()
        print(f"✓ Model loaded: {md['model_version']} ({md['algorithm']})")
    except Exception as e:
        print(f"⚠ Model load failed at startup: {e}")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)