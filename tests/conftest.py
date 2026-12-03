"""
Pytest configuration and fixtures.
"""

import pytest
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_db():
    """Provide test database connection."""
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["yubi_wealth_test"]
    
    yield db
    
    # Cleanup
    await client.drop_database("yubi_wealth_test")
    client.close()
