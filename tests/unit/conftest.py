"""Fixtures for unit tests."""

from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session


@pytest.fixture
def mock_db() -> MagicMock:
    """Provide a mocked SQLAlchemy session."""
    return MagicMock(spec=Session)
