"""
Application configuration module.

Handles all environment variables and application settings.
Uses pydantic-settings for validation and type coercion.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Attributes:
        mqtt_broker: Hostname of the MQTT broker (default: mosquitto)
        mqtt_port: Port number for MQTT connection (default: 1883)
        mqtt_topic: MQTT topic pattern to subscribe to
        mongodb_url: MongoDB connection string
        mongodb_db: MongoDB database name
        log_level: Logging level (default: INFO)
    """
    
    # MQTT Configuration
    mqtt_broker: str = os.getenv("MQTT_BROKER", "mosquitto")
    mqtt_port: int = int(os.getenv("MQTT_PORT", "1883"))
    mqtt_topic: str = "sensors/+/data"
    mqtt_username: Optional[str] = os.getenv("MQTT_USERNAME", None)
    mqtt_password: Optional[str] = os.getenv("MQTT_PASSWORD", None)
    
    # MongoDB Configuration
    mongodb_url: str = os.getenv("MONGODB_URL", "mongodb://mongodb:27017")
    mongodb_db: str = os.getenv("MONGODB_DB", "iot_sensors")
    
    # Application Configuration
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Device status threshold (seconds)
    device_online_threshold: int = 10
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()

