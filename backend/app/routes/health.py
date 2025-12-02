"""
Health check API routes.

Provides endpoints for monitoring application health and status.
"""

import logging

from fastapi import APIRouter

from app.database import database
from app.mqtt_handler import mqtt_handler
from app.websocket import manager
from app.models import HealthResponse

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health"])


@router.get(
    "/",
    response_model=HealthResponse,
    summary="Root Health Check",
    description="Basic health check endpoint."
)
async def root() -> HealthResponse:
    """
    Root endpoint for basic health check.
    
    Returns:
        HealthResponse: Basic status message
    """
    return HealthResponse(
        message="IoT Sensor Dashboard API",
        status="running"
    )


@router.get(
    "/health",
    summary="Detailed Health Check",
    description="Detailed health check with component status."
)
async def health_check() -> dict:
    """
    Detailed health check endpoint.
    
    Returns status of all major components:
    - Database connection
    - MQTT connection
    - WebSocket connections
    
    Returns:
        dict: Health status of all components
    """
    # Check database connection
    db_status = "connected" if database.client is not None else "disconnected"
    
    # Check MQTT connection
    mqtt_status = "connected" if mqtt_handler.is_connected else "disconnected"
    
    # Get WebSocket connection count
    ws_connections = manager.connection_count
    
    # Determine overall health
    overall_status = "healthy"
    if db_status == "disconnected" or mqtt_status == "disconnected":
        overall_status = "degraded"
    
    return {
        "status": overall_status,
        "components": {
            "database": db_status,
            "mqtt": mqtt_status,
            "websocket_clients": ws_connections
        }
    }

