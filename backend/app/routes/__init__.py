# Routes Package
from .plants import router as plants_router
from .analysis import router as analysis_router
from .alerts import router as alerts_router

__all__ = ["plants_router", "analysis_router", "alerts_router"]
