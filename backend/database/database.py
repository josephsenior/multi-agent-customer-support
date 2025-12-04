"""
Database connection and session management.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import os

# Database URL - defaults to SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./customer_support.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables."""
    # Import all models to register them with their Base
    from ..models.ticket import TicketDB, Base as TicketBase
    from ..models.conversation import ConversationDB, MessageDB, Base as ConvBase
    
    # Create all tables - both bases share the same metadata
    # We need to combine them
    from sqlalchemy import MetaData
    metadata = MetaData()
    
    # Import all tables
    for table in TicketBase.metadata.tables.values():
        table.create(bind=engine, checkfirst=True)
    for table in ConvBase.metadata.tables.values():
        table.create(bind=engine, checkfirst=True)


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI.
    
    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

