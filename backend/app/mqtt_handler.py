"""
MQTT client handler module.

Manages MQTT connection to Mosquitto broker, subscribes to sensor topics,
processes incoming messages, and integrates with database and WebSocket.
"""

import asyncio
import json
import logging
import threading
from typing import Callable, Optional

import paho.mqtt.client as mqtt

from app.config import settings
from app.database import database
from app.models import SensorData, WebSocketMessage
from app.websocket import manager

logger = logging.getLogger(__name__)


class MQTTHandler:
    """
    MQTT client handler for sensor data ingestion.
    
    Connects to the MQTT broker, subscribes to sensor topics,
    and processes incoming sensor readings.
    
    Attributes:
        client: Paho MQTT client instance
        is_connected: Connection status flag
    """
    
    def __init__(self):
        """Initialize MQTT handler with client configuration."""
        self.client = mqtt.Client(client_id="iot_backend", protocol=mqtt.MQTTv311)
        self.is_connected = False
        self.loop = None  # Main event loop reference
        
        # Set MQTT authentication if credentials are provided
        if settings.mqtt_username and settings.mqtt_password:
            self.client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
            logger.info("MQTT authentication enabled")
        
        self._setup_callbacks()
    
    def _setup_callbacks(self) -> None:
        """Configure MQTT client callbacks."""
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
    
    def _on_connect(
        self,
        client: mqtt.Client,
        userdata: any,
        flags: dict,
        rc: int
    ) -> None:
        """
        Callback for when the client connects to the broker.
        
        Args:
            client: MQTT client instance
            userdata: User data passed to callbacks
            flags: Response flags from the broker
            rc: Connection result code (0 = success)
        """
        if rc == 0:
            self.is_connected = True
            logger.info(f"Connected to MQTT broker at {settings.mqtt_broker}:{settings.mqtt_port}")
            
            # Subscribe to sensor topic
            client.subscribe(settings.mqtt_topic)
            logger.info(f"Subscribed to topic: {settings.mqtt_topic}")
        else:
            self.is_connected = False
            logger.error(f"Failed to connect to MQTT broker. Return code: {rc}")
    
    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata: any,
        rc: int
    ) -> None:
        """
        Callback for when the client disconnects from the broker.
        
        Args:
            client: MQTT client instance
            userdata: User data passed to callbacks
            rc: Disconnection reason code
        """
        self.is_connected = False
        if rc != 0:
            logger.warning(f"Unexpected MQTT disconnection. Code: {rc}. Attempting reconnect...")
        else:
            logger.info("Disconnected from MQTT broker")
    
    def _on_message(
        self,
        client: mqtt.Client,
        userdata: any,
        msg: mqtt.MQTTMessage
    ) -> None:
        """
        Callback for when a message is received from the broker.
        
        Parses the JSON payload, validates it, stores in database,
        and broadcasts to WebSocket clients.
        
        Args:
            client: MQTT client instance
            userdata: User data passed to callbacks
            msg: The received MQTT message
        """
        try:
            # Decode and parse JSON payload
            payload = json.loads(msg.payload.decode('utf-8'))
            logger.debug(f"Received message on {msg.topic}: {payload}")
            
            # Validate required fields
            required_fields = ["device_id", "temperature", "humidity", "timestamp"]
            if not all(field in payload for field in required_fields):
                logger.warning(f"Invalid payload - missing required fields: {payload}")
                return
            
            # Validate data types and ranges
            try:
                sensor_data = SensorData(
                    device_id=payload["device_id"],
                    temperature=float(payload["temperature"]),
                    humidity=float(payload["humidity"]),
                    timestamp=int(payload["timestamp"])
                )
            except ValueError as e:
                logger.warning(f"Invalid sensor data values: {e}")
                return
            
            # Process message asynchronously
            self._process_message_async(sensor_data)
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in MQTT message: {e}")
        except Exception as e:
            logger.error(f"Error processing MQTT message: {e}", exc_info=True)
    
    def _process_message_async(self, sensor_data: SensorData) -> None:
        """
        Process sensor data using the main event loop.
        
        Schedules async operations on the main application loop
        to ensure thread safety and connection pooling.
        
        Args:
            sensor_data: Validated sensor data to process
        """
        if self.loop and self.loop.is_running():
            asyncio.run_coroutine_threadsafe(
                self._handle_sensor_data(sensor_data),
                self.loop
            )
        else:
            logger.error("Main event loop not available for processing message")
    
    async def _handle_sensor_data(self, sensor_data: SensorData) -> None:
        """
        Async handler for sensor data.
        
        Stores in database and broadcasts via WebSocket.
        
        Args:
            sensor_data: Validated sensor data
        """
        # Store in database
        await self._store_sensor_data(sensor_data)
        
        # Broadcast to WebSocket clients
        ws_message = WebSocketMessage(
            type="sensor_data",
            device_id=sensor_data.device_id,
            temperature=sensor_data.temperature,
            humidity=sensor_data.humidity,
            timestamp=sensor_data.timestamp
        )
        await manager.broadcast(ws_message.model_dump())
    
    async def _store_sensor_data(self, sensor_data: SensorData) -> None:
        """
        Store sensor reading in MongoDB.
        
        Args:
            sensor_data: Sensor data to store
        """
        if database.sensor_collection is None:
            logger.error("Database not connected - cannot store sensor data")
            return
        
        try:
            await database.sensor_collection.insert_one(sensor_data.model_dump())
            logger.debug(f"Stored sensor data for device: {sensor_data.device_id}")
        except Exception as e:
            logger.error(f"Failed to store sensor data: {e}")
    
    def start(self) -> None:
        """
        Start the MQTT client in a background thread.
        
        Connects to the broker and starts the network loop.
        """
        # Capture the running event loop
        try:
            self.loop = asyncio.get_running_loop()
        except RuntimeError:
            logger.warning("Could not capture running event loop")

        logger.info(f"Starting MQTT client - connecting to {settings.mqtt_broker}:{settings.mqtt_port}")
        
        def mqtt_loop():
            """Run MQTT client loop in separate thread."""
            try:
                self.client.connect(settings.mqtt_broker, settings.mqtt_port, keepalive=60)
                self.client.loop_forever()
            except Exception as e:
                logger.error(f"MQTT connection error: {e}")
        
        mqtt_thread = threading.Thread(target=mqtt_loop, daemon=True, name="mqtt-thread")
        mqtt_thread.start()
        logger.info("MQTT client thread started")
    
    def stop(self) -> None:
        """
        Stop the MQTT client and disconnect from broker.
        """
        logger.info("Stopping MQTT client...")
        self.client.disconnect()
        self.is_connected = False


# Global MQTT handler instance
mqtt_handler = MQTTHandler()
