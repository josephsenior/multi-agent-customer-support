"""
Database models for the Customer Support System.
"""

from .conversation import Conversation, Message
from .ticket import Ticket, TicketStatus

__all__ = ["Ticket", "TicketStatus", "Conversation", "Message"]

