"""
Conversation and message models.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel

# Use the same Base as ticket model
from .ticket import Base


class ConversationDB(Base):
    """Database model for conversations."""
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=True)
    customer_id = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    messages = relationship("MessageDB", back_populates="conversation", cascade="all, delete-orphan")


class MessageDB(Base):
    """Database model for messages."""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    role = Column(String)  # "user", "assistant", "system", "agent"
    content = Column(Text)
    agent_name = Column(String, nullable=True)  # Which agent responded
    created_at = Column(DateTime, default=datetime.utcnow)
    
    conversation = relationship("ConversationDB", back_populates="messages")


class Message(BaseModel):
    """Pydantic model for messages."""
    id: Optional[int] = None
    conversation_id: Optional[int] = None
    role: str  # "user", "assistant", "system", "agent"
    content: str
    agent_name: Optional[str] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class Conversation(BaseModel):
    """Pydantic model for conversations."""
    id: Optional[int] = None
    ticket_id: Optional[int] = None
    customer_id: str
    messages: List[Message] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class MessageCreate(BaseModel):
    """Model for creating a new message."""
    conversation_id: int
    role: str
    content: str
    agent_name: Optional[str] = None

