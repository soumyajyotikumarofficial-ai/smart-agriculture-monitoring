# Routes Package
from .plants import router as plants_router
from .sensor_data import router as sensor_data_router
from .analysis import router as analysis_router
from .analysis_results import router as analysis_results_router
from .alerts import router as alerts_router

__all__ = ["plants_router", "sensor_data_router", "analysis_router", "analysis_results_router", "alerts_router"]
