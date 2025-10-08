"""
Pytest configuration and fixtures for MCP server tests.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from decimal import Decimal
from datetime import datetime
from typing import Dict, Any, List

# Add the src directory to the path for imports
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

# No ecommerce imports remain; simplified test setup


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# No database mocks needed for current minimal server


# Removed sample ecommerce data fixtures


# Removed sample ecommerce data fixtures


# Removed ecommerce request fixtures


# Removed ecommerce request fixtures


# Removed ecommerce model fixtures


# Removed ecommerce model fixtures


# Removed ecommerce service with mocks


# Removed ecommerce mock responses


# Removed ecommerce mock responses


# Removed ecommerce mock responses
