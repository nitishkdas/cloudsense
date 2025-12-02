"""
Pydantic models for request/response validation.

Defines data schemas for sensor readings, API responses,
and WebSocket messages.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class SensorData(BaseModel):
    """
    Sensor reading data model.
    
    Represents a single sensor reading from an ESP32 device.
    
    Attributes:
        device_id: Unique identifier for the device (e.g., 'esp_01')
        temperature: Temperature reading in Celsius (-40 to 80)
        humidity: Relative humidity percentage (0 to 100)
        timestamp: Unix timestamp of the reading
    """
    device_id: str = Field(..., description="Unique device identifier", example="esp_01")
    temperature: float = Field(..., description="Temperature in Celsius", ge=-40, le=80)
    humidity: float = Field(..., description="Relative humidity percentage", ge=0, le=100)
    timestamp: int = Field(..., description="Unix timestamp of reading")


class SensorDataResponse(SensorData):
    """
    Response model for sensor data API endpoints.
    
    Inherits all fields from SensorData.
    """
    pass


class HistoryResponse(BaseModel):
    """
    Response model for historical data queries.
    
    Attributes:
        data: List of sensor readings
        count: Number of readings returned
    """
    data: List[SensorData]
    count: int


class DevicesResponse(BaseModel):
    """
    Response model for device listing endpoint.
    
    Attributes:
        devices: List of unique device IDs
    """
    devices: List[str] = Field(..., description="List of unique device identifiers")


class WebSocketMessage(BaseModel):
    """
    WebSocket message model for real-time sensor updates.
    
    Attributes:
        type: Message type identifier (always 'sensor_data' for sensor updates)
        device_id: Device that sent the reading
        temperature: Temperature value
        humidity: Humidity value
        timestamp: Unix timestamp
    """
    type: str = Field(default="sensor_data", description="Message type")
    device_id: str
    temperature: float
    humidity: float
    timestamp: int


class HealthResponse(BaseModel):
    """
    Health check response model.
    
    Attributes:
        message: Status message
        status: Current status ('running', 'degraded', 'error')
    """
    message: str
    status: str = Field(default="running")

