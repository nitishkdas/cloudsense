"""
Database module for MongoDB connection and operations.

Provides async MongoDB client setup, connection management,
and database index creation.
"""

import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection

from app.config import settings

logger = logging.getLogger(__name__)


class Database:
    """
    MongoDB database manager.
    
    Handles connection lifecycle and provides access to collections.
    """
    
    def __init__(self):
        """Initialize database manager with None connections."""
        self.client: AsyncIOMotorClient | None = None
        self.db: AsyncIOMotorDatabase | None = None
        self.sensor_collection: AsyncIOMotorCollection | None = None
    
    async def connect(self) -> None:
        """
        Establish connection to MongoDB.
        
        Creates the client, connects to the database, and sets up
        the sensor_data collection reference.
        """
        logger.info(f"Connecting to MongoDB at {settings.mongodb_url}")
        
        self.client = AsyncIOMotorClient(settings.mongodb_url)
        self.db = self.client[settings.mongodb_db]
        self.sensor_collection = self.db["sensor_data"]
        
        logger.info(f"Connected to database: {settings.mongodb_db}")
    
    async def disconnect(self) -> None:
        """
        Close the MongoDB connection.
        
        Should be called during application shutdown.
        """
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
    
    async def create_indexes(self) -> None:
        """
        Create database indexes for optimal query performance.
        
        Creates the following indexes:
        - Compound index on (device_id, timestamp) for device history queries
        - Single index on device_id for device listing
        - Single index on timestamp for time-based queries
        """
        if self.sensor_collection is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        
        logger.info("Creating database indexes...")
        
        # Compound index for efficient device history queries
        await self.sensor_collection.create_index(
            [("device_id", 1), ("timestamp", -1)],
            name="device_timestamp_idx"
        )
        
        # Single field indexes
        await self.sensor_collection.create_index("device_id", name="device_id_idx")
        await self.sensor_collection.create_index("timestamp", name="timestamp_idx")
        
        logger.info("Database indexes created successfully")


# Global database instance
database = Database()


async def get_collection() -> AsyncIOMotorCollection:
    """
    Get the sensor data collection.
    
    Returns:
        AsyncIOMotorCollection: The sensor_data collection
        
    Raises:
        RuntimeError: If database is not connected
    """
    if database.sensor_collection is None:
        raise RuntimeError("Database not connected")
    return database.sensor_collection

