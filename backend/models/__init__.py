"""
Database models for the Customer Support System.
"""

from .ticket import Ticket, TicketStatus
from .conversation import Conversation, Message

__all__ = ["Ticket", "TicketStatus", "Conversation", "Message"]

