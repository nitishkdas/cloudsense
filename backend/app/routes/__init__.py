"""
API routes package.

Contains modular route definitions for different API endpoints.
"""

from app.routes.data import router as data_router
from app.routes.devices import router as devices_router
from app.routes.health import router as health_router

__all__ = ["data_router", "devices_router", "health_router"]

