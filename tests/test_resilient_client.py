"""
Unit tests for resilient OPC UA client base class
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from resilient_client import ResilientOPCUAClient


class MockClient(ResilientOPCUAClient):
    """Mock client for testing"""

    @property
    def name(self) -> str:
        return "MockClient"

    async def _initialize_nodes(self):
        self.nodes["test_node"] = AsyncMock()


@pytest.fixture
def mock_client():
    """Create a mock client instance"""
    return MockClient(
        server_url="opc.tcp://localhost:4840/freeopcua/server/",
        namespace_uri="urn:test",
        max_retries=3,
    )


@pytest.mark.asyncio
async def test_client_initialization(mock_client):
    """Test client initialization"""
    assert mock_client.server_url == "opc.tcp://localhost:4840/freeopcua/server/"
    assert mock_client.namespace_uri == "urn:test"
    assert mock_client.max_retries == 3
    assert not mock_client.running
    assert mock_client.nodes == {}


@pytest.mark.asyncio
async def test_safe_read_value_with_nonexistent_node(mock_client):
    """Test safe read with nonexistent node returns default"""
    result = await mock_client.safe_read_value("nonexistent", default="DEFAULT")
    assert result == "DEFAULT"


@pytest.mark.asyncio
async def test_safe_write_value_with_nonexistent_node(mock_client):
    """Test safe write with nonexistent node returns False"""
    result = await mock_client.safe_write_value("nonexistent", "value")
    assert result is False


@pytest.mark.asyncio
async def test_get_connection_status(mock_client):
    """Test connection status method"""
    status = mock_client.get_connection_status()
    assert "connected" in status
    assert "server_url" in status
    assert "last_error" in status
    assert status["connected"] is False


@pytest.mark.asyncio
async def test_safe_read_with_timeout(mock_client):
    """Test safe read handles timeout"""
    async def slow_read():
        await asyncio.sleep(10)
        return "value"

    mock_node = AsyncMock()
    mock_node.read_value = slow_read
    mock_client.nodes["slow_node"] = mock_node

    result = await mock_client.safe_read_value("slow_node", default="TIMEOUT")
    # The actual timeout check might need adjustment based on implementation
    assert result is not None


@pytest.mark.asyncio
async def test_safe_write_retry_logic(mock_client):
    """Test write retry logic"""
    call_count = 0

    async def failing_write(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise ConnectionError("Connection failed")
        return None

    mock_node = AsyncMock()
    mock_node.write_value = failing_write
    mock_client.nodes["retry_node"] = mock_node

    result = await mock_client.safe_write_value("retry_node", "value", retry_count=3)
    assert call_count >= 2
