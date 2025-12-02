"""
Devices API routes.

Provides endpoints for device management and listing.
"""

import logging

from fastapi import APIRouter, HTTPException

from app.database import database
from app.models import DevicesResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Devices"])


@router.get(
    "/devices",
    response_model=DevicesResponse,
    summary="Get All Devices",
    description="Retrieve a list of all unique device IDs that have sent data."
)
async def get_devices() -> DevicesResponse:
    """
    Get list of all unique device IDs in the database.
    
    Returns:
        DevicesResponse: Object containing list of device IDs
        
    Raises:
        HTTPException: 503 if database is not available
    """
    if database.sensor_collection is None:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        devices = await database.sensor_collection.distinct("device_id")
        logger.debug(f"Retrieved {len(devices)} unique devices")
        return DevicesResponse(devices=devices)
    except Exception as e:
        logger.error(f"Error fetching devices: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch devices")

