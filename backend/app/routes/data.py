"""
Data API routes.

Provides endpoints for retrieving sensor data:
- Latest readings
- Historical data
"""

import logging
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Query

from app.database import database
from app.models import SensorData, SensorDataResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/data", tags=["Sensor Data"])


@router.get(
    "/latest",
    response_model=SensorDataResponse,
    summary="Get Latest Sensor Reading",
    description="Retrieve the most recent sensor reading, optionally filtered by device ID."
)
async def get_latest_data(
    device_id: Optional[str] = Query(
        None,
        description="Filter by specific device ID",
        example="esp_01"
    )
) -> SensorDataResponse:
    """
    Get the latest sensor reading from the database.
    
    Args:
        device_id: Optional device ID to filter results
        
    Returns:
        SensorDataResponse: The most recent sensor reading
        
    Raises:
        HTTPException: 404 if no data is found
    """
    if database.sensor_collection is None:
        raise HTTPException(status_code=503, detail="Database not available")
    
    # Build query
    query = {}
    if device_id:
        query["device_id"] = device_id
    
    # Fetch latest reading
    cursor = database.sensor_collection.find(query).sort("timestamp", -1).limit(1)
    result = await cursor.to_list(length=1)
    
    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"No data found{' for device ' + device_id if device_id else ''}"
        )
    
    data = result[0]
    logger.debug(f"Retrieved latest data for device: {data.get('device_id')}")
    
    return SensorDataResponse(
        device_id=data["device_id"],
        temperature=data["temperature"],
        humidity=data["humidity"],
        timestamp=data["timestamp"]
    )


@router.get(
    "/history",
    response_model=List[SensorDataResponse],
    summary="Get Historical Sensor Data",
    description="Retrieve historical sensor readings with optional device filter and limit."
)
async def get_history(
    device_id: Optional[str] = Query(
        None,
        description="Filter by specific device ID",
        example="esp_01"
    ),
    limit: int = Query(
        20,
        ge=1,
        le=1000,
        description="Maximum number of readings to return"
    )
) -> List[SensorDataResponse]:
    """
    Get historical sensor readings from the database.
    
    Args:
        device_id: Optional device ID to filter results
        limit: Maximum number of readings to return (default: 20, max: 1000)
        
    Returns:
        List[SensorDataResponse]: List of sensor readings sorted by timestamp descending
    """
    if database.sensor_collection is None:
        raise HTTPException(status_code=503, detail="Database not available")
    
    # Build query
    query = {}
    if device_id:
        query["device_id"] = device_id
    
    # Fetch historical readings
    cursor = database.sensor_collection.find(query).sort("timestamp", -1).limit(limit)
    results = await cursor.to_list(length=limit)
    
    logger.debug(f"Retrieved {len(results)} historical readings{' for device ' + device_id if device_id else ''}")
    
    return [
        SensorDataResponse(
            device_id=doc["device_id"],
            temperature=doc["temperature"],
            humidity=doc["humidity"],
            timestamp=doc["timestamp"]
        )
        for doc in results
    ]

