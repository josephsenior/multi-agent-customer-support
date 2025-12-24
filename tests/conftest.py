"""
Pytest configuration and fixtures.
"""

import os
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.api.main import app
from backend.database.database import get_db
from backend.models.ticket import Base

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test_customer_support.db"

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create test session factory
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    # Create tables
    Base.metadata.create_all(bind=test_engine)
    
    # Create session
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Drop tables after test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_ticket_data():
    """Sample ticket data for testing."""
    return {
        "customer_id": "test_customer_001",
        "subject": "Test Issue",
        "description": "This is a test issue description",
        "priority": "medium"
    }


@pytest.fixture
def sample_message_data():
    """Sample message data for testing."""
    return {
        "customer_id": "test_customer_001",
        "message": "I need help with my account",
        "priority": "medium"
    }

