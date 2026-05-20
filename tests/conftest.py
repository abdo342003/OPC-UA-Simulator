"""
Pytest configuration and fixtures for OPC UA tests
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add project directories to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "Controleur OPC UA"))
sys.path.insert(0, str(project_root / "Serveur OPC UA"))


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def mock_opcua_server():
    """Mock OPC UA server for testing"""
    # In a real scenario, this would start a test OPC UA server
    # For now, it's a placeholder
    yield None


@pytest.fixture
def test_timeout():
    """Default test timeout in seconds"""
    return 30


@pytest.mark.asyncio
async def test_pytest_asyncio_integration():
    """Basic test to verify pytest-asyncio is working"""
    result = await asyncio.sleep(0.01)
    assert result is None
