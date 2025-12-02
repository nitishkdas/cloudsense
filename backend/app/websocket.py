"""
WebSocket connection manager module.

Handles WebSocket client connections, disconnections,
and broadcasting messages to all connected clients.
"""

import logging
from typing import List, Dict, Any
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time data streaming.
    
    Maintains a list of active WebSocket connections and provides
    methods for connecting, disconnecting, and broadcasting messages.
    
    Attributes:
        active_connections: List of currently connected WebSocket clients
    """
    
    def __init__(self):
        """Initialize the connection manager with an empty connection list."""
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket) -> None:
        """
        Accept and register a new WebSocket connection.
        
        Args:
            websocket: The WebSocket connection to accept
        """
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket) -> None:
        """
        Remove a WebSocket connection from the active list.
        
        Args:
            websocket: The WebSocket connection to remove
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: Dict[str, Any]) -> None:
        """
        Send a message to all connected WebSocket clients.
        
        Iterates through all active connections and sends the message.
        Failed sends are logged but don't affect other clients.
        
        Args:
            message: Dictionary to send as JSON to all clients
        """
        disconnected: List[WebSocket] = []
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Failed to send message to client: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    @property
    def connection_count(self) -> int:
        """
        Get the number of active connections.
        
        Returns:
            int: Number of currently connected clients
        """
        return len(self.active_connections)


# Global connection manager instance
manager = ConnectionManager()

