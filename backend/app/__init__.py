"""
IoT Sensor Dashboard Backend Application.

A FastAPI-based backend service that:
- Subscribes to MQTT topics for sensor data
- Stores sensor readings in MongoDB
- Broadcasts real-time updates via WebSocket
- Provides REST API endpoints for data retrieval
"""

__version__ = "1.0.0"

