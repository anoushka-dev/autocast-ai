"""Centralized configuration for AutoCast AI backend."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_PROCESSED = REPO_ROOT / "data" / "processed"
MODELS_DIR = REPO_ROOT / "models"
MODEL_PATH = MODELS_DIR / "autocast_global_v1.joblib"
METADATA_PATH = MODELS_DIR / "metadata" / "global_model_v1.json"
DB_PATH = REPO_ROOT / "backend" / "autocast.db"
DB_URL = f"sqlite:///{DB_PATH}"

DEFAULT_HORIZONS = list(range(1, 13))
MAX_HORIZON = 12