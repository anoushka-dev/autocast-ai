# backend/services/model_registry.py
"""Thread-safe singleton for the loaded model + metadata. Loaded once at startup."""
import json
import threading

from backend.config import MODEL_PATH, METADATA_PATH
from backend.forecasting.model import ForecastModel

_lock = threading.Lock()
_model = None
_metadata = None


def get_model() -> ForecastModel:
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                _model = ForecastModel.load(str(MODEL_PATH))
    return _model


def get_metadata() -> dict:
    global _metadata
    if _metadata is None:
        with _lock:
            if _metadata is None:
                with open(METADATA_PATH) as f:
                    _metadata = json.load(f)
    return _metadata