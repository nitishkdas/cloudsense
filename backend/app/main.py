"""
IoT Sensor Dashboard - Main Application Entry Point.

This module initializes the FastAPI application, configures middleware,
registers routes, and manages the application lifecycle.

Usage:
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import database
from app.mqtt_handler import mqtt_handler
from app.websocket import manager
from app.routes import data_router, devices_router, health_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events:
    - Startup: Connect to database, create indexes, start MQTT client
    - Shutdown: Disconnect MQTT, close database connection
    
    Args:
        app: FastAPI application instance
        
    Yields:
        None: Control returns to the application
    """
    # ==================== STARTUP ====================
    logger.info("Starting IoT Sensor Dashboard API...")
    
    # Connect to MongoDB
    await database.connect()
    await database.create_indexes()
    
    # Start MQTT client
    mqtt_handler.start()
    
    logger.info("Application startup complete")
    
    yield
    
    # ==================== SHUTDOWN ====================
    logger.info("Shutting down IoT Sensor Dashboard API...")
    
    # Stop MQTT client
    mqtt_handler.stop()
    
    # Close database connection
    await database.disconnect()
    
    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="IoT Sensor Dashboard API",
    description="""
    A real-time IoT sensor monitoring API that:
    
    - Receives sensor data from ESP32 devices via MQTT
    - Stores readings in MongoDB
    - Streams real-time updates via WebSocket
    - Provides REST endpoints for data retrieval
    
    ## Features
    
    - **Multi-device support**: Monitor multiple ESP32 sensors
    - **Real-time updates**: WebSocket streaming for live data
    - **Historical data**: Query past sensor readings
    - **Device discovery**: Auto-detect new devices
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== REGISTER ROUTES ====================

# Health check routes
app.include_router(health_router)

# Data API routes
app.include_router(data_router)

# Devices API routes
app.include_router(devices_router)


# ==================== WEBSOCKET ENDPOINT ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time sensor data streaming.
    
    Clients connect to this endpoint to receive live sensor
    updates as they arrive from ESP32 devices.
    
    Message Format (sent to clients):
    ```json
    {
        "type": "sensor_data",
        "device_id": "esp_01",
        "temperature": 25.5,
        "humidity": 60.0,
        "timestamp": 1732189200
    }
    ```
    
    Args:
        websocket: WebSocket connection instance
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Keep connection alive and handle incoming messages
            # Clients can send ping/pong or other control messages
            data = await websocket.receive_text()
            logger.debug(f"Received WebSocket message: {data}")
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket client disconnected gracefully")
    except Exception as e:
        manager.disconnect(websocket)
        logger.warning(f"WebSocket connection error: {e}")


# ==================== MAIN ENTRY POINT ====================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.log_level.lower()
    )

