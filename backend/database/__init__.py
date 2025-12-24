"""
Database configuration and session management.
"""

from ..models.ticket import Base
from .database import engine, get_db, init_db

__all__ = ["get_db", "init_db", "engine", "Base"]

