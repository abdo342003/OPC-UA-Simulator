"""
Base class for resilient OPC UA clients with automatic reconnection,
retry logic, and comprehensive error handling.
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from asyncua import Client
from asyncua.ua.uaerrors import UaError

logger = logging.getLogger(__name__)


class ResilientOPCUAClient(ABC):
    """Base class for resilient OPC UA client simulators"""

    def __init__(
        self,
        server_url: str = "opc.tcp://localhost:4840/freeopcua/server/",
        namespace_uri: str = "",
        max_retries: int = 5,
        initial_retry_delay: float = 2.0,
        max_retry_delay: float = 30.0,
    ):
        self.server_url = server_url
        self.namespace_uri = namespace_uri
        self.max_retries = max_retries
        self.initial_retry_delay = initial_retry_delay
        self.max_retry_delay = max_retry_delay

        self.client: Optional[Client] = None
        self.namespace_idx: Optional[int] = None
        self.nodes: Dict[str, Any] = {}
        self.running = False
        self.last_connection_error: Optional[str] = None
        self.connection_attempts = 0
        self.last_connection_time: Optional[datetime] = None

    async def connect_with_retry(self) -> bool:
        """Connect to OPC UA server with exponential backoff retry logic"""
        retry_delay = self.initial_retry_delay

        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"[{self.name}] Connection attempt {attempt}/{self.max_retries}...")
                self.client = Client(self.server_url)

                # Set connection timeout
                self.client.session_timeout = 30000

                await asyncio.wait_for(self.client.connect(), timeout=15.0)
                logger.info(f"[{self.name}] Connected to {self.server_url}")

                # Retrieve namespace
                if self.namespace_uri:
                    self.namespace_idx = await asyncio.wait_for(
                        self.client.get_namespace_index(self.namespace_uri),
                        timeout=10.0,
                    )
                    logger.info(
                        f"[{self.name}] Namespace '{self.namespace_uri}' found at index {self.namespace_idx}"
                    )

                # Initialize nodes
                await self._initialize_nodes()

                self.connection_attempts = 0
                self.last_connection_time = datetime.now()
                self.last_connection_error = None
                return True

            except asyncio.TimeoutError:
                self.last_connection_error = f"Connection timeout on attempt {attempt}"
                logger.warning(f"[{self.name}] {self.last_connection_error}")
            except (UaError, ConnectionRefusedError, OSError) as e:
                self.last_connection_error = f"{type(e).__name__}: {str(e)}"
                logger.warning(f"[{self.name}] Connection failed: {self.last_connection_error}")
            except Exception as e:
                self.last_connection_error = f"Unexpected error: {type(e).__name__}: {str(e)}"
                logger.error(f"[{self.name}] Unexpected error: {self.last_connection_error}")

            if attempt < self.max_retries:
                logger.info(f"[{self.name}] Retrying in {retry_delay:.1f} seconds...")
                await asyncio.sleep(retry_delay)

                # Exponential backoff with jitter
                retry_delay = min(
                    self.max_retry_delay, retry_delay * 1.5 + (0.1 * attempt)
                )

        logger.critical(
            f"[{self.name}] Failed to connect after {self.max_retries} attempts. "
            f"Last error: {self.last_connection_error}"
        )
        return False

    async def disconnect(self):
        """Safe disconnection"""
        try:
            if self.client:
                self.running = False
                await self.client.disconnect()
                logger.info(f"[{self.name}] Disconnected")
        except Exception as e:
            logger.error(f"[{self.name}] Error during disconnect: {e}")

    async def safe_read_value(self, node_key: str, default: Any = None) -> Any:
        """Safely read node value with error handling"""
        try:
            if node_key not in self.nodes:
                logger.warning(f"[{self.name}] Node '{node_key}' not found")
                return default

            node = self.nodes[node_key]
            value = await asyncio.wait_for(node.read_value(), timeout=5.0)
            return value
        except asyncio.TimeoutError:
            logger.error(f"[{self.name}] Timeout reading '{node_key}'")
            return default
        except (UaError, AttributeError) as e:
            logger.error(f"[{self.name}] Error reading '{node_key}': {e}")
            return default
        except Exception as e:
            logger.error(f"[{self.name}] Unexpected error reading '{node_key}': {e}")
            return default

    async def safe_write_value(self, node_key: str, value: Any, retry_count: int = 3) -> bool:
        """Safely write node value with auto-retry"""
        for attempt in range(1, retry_count + 1):
            try:
                if node_key not in self.nodes:
                    logger.warning(f"[{self.name}] Node '{node_key}' not found")
                    return False

                node = self.nodes[node_key]
                await asyncio.wait_for(node.write_value(value), timeout=5.0)
                logger.debug(f"[{self.name}] Wrote '{node_key}' = {value}")
                return True

            except asyncio.TimeoutError:
                logger.warning(f"[{self.name}] Write timeout for '{node_key}' (attempt {attempt})")
            except (UaError, AttributeError) as e:
                logger.warning(f"[{self.name}] Write error for '{node_key}': {e}")
            except Exception as e:
                logger.error(f"[{self.name}] Unexpected write error for '{node_key}': {e}")

            if attempt < retry_count:
                await asyncio.sleep(0.5)

        logger.error(f"[{self.name}] Failed to write '{node_key}' after {retry_count} attempts")
        return False

    async def _initialize_nodes(self):
        """Override this method to initialize nodes in subclass"""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Client name for logging"""
        pass

    def get_connection_status(self) -> Dict[str, Any]:
        """Get connection status information"""
        return {
            "connected": self.client is not None,
            "server_url": self.server_url,
            "last_connection_time": self.last_connection_time.isoformat()
            if self.last_connection_time
            else None,
            "last_error": self.last_connection_error,
            "connection_attempts": self.connection_attempts,
        }

    async def maintain_connection(self):
        """Maintain connection with periodic health checks"""
        while self.running:
            try:
                # Health check: try to read any node
                if self.nodes:
                    first_node_key = list(self.nodes.keys())[0]
                    await self.safe_read_value(first_node_key)

                await asyncio.sleep(30)  # Check every 30 seconds

            except Exception as e:
                logger.warning(f"[{self.name}] Health check failed: {e}")
                self.running = False
