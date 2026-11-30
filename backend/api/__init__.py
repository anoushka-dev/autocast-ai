from .core import core_bp
from .markets import markets_bp
from .forecast import forecast_bp
from .insights import insights_bp
from .inventory import inventory_bp

ALL_BLUEPRINTS = [core_bp, markets_bp, forecast_bp, insights_bp, inventory_bp]