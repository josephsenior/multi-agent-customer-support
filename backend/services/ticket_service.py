"""
Ticket service for managing tickets.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from ..models.ticket import Ticket, TicketCreate, TicketUpdate, TicketStatus, TicketDB
from ..models.conversation import ConversationDB


class TicketService:
    """Service for ticket management."""
    
    @staticmethod
    def create_ticket(db: Session, ticket_data: TicketCreate) -> Ticket:
        """Create a new ticket."""
        db_ticket = TicketDB(
            customer_id=ticket_data.customer_id,
            subject=ticket_data.subject,
            description=ticket_data.description,
            priority=ticket_data.priority.value,
            status=TicketStatus.OPEN.value
        )
        db.add(db_ticket)
        db.commit()
        db.refresh(db_ticket)
        return Ticket.model_validate(db_ticket)
    
    @staticmethod
    def get_ticket(db: Session, ticket_id: int) -> Optional[Ticket]:
        """Get a ticket by ID."""
        db_ticket = db.query(TicketDB).filter(TicketDB.id == ticket_id).first()
        return Ticket.model_validate(db_ticket) if db_ticket else None
    
    @staticmethod
    def get_tickets_by_customer(db: Session, customer_id: str) -> List[Ticket]:
        """Get all tickets for a customer."""
        db_tickets = db.query(TicketDB).filter(TicketDB.customer_id == customer_id).all()
        return [Ticket.model_validate(t) for t in db_tickets]
    
    @staticmethod
    def get_all_tickets(db: Session, skip: int = 0, limit: int = 100) -> List[Ticket]:
        """Get all tickets with pagination."""
        db_tickets = db.query(TicketDB).offset(skip).limit(limit).all()
        return [Ticket.model_validate(t) for t in db_tickets]
    
    @staticmethod
    def update_ticket(db: Session, ticket_id: int, ticket_update: TicketUpdate) -> Optional[Ticket]:
        """Update a ticket."""
        db_ticket = db.query(TicketDB).filter(TicketDB.id == ticket_id).first()
        if not db_ticket:
            return None
        
        if ticket_update.status:
            db_ticket.status = ticket_update.status.value
            if ticket_update.status == TicketStatus.RESOLVED:
                db_ticket.resolved_at = datetime.utcnow()
        
        if ticket_update.priority:
            db_ticket.priority = ticket_update.priority.value
        
        if ticket_update.assigned_agent:
            db_ticket.assigned_agent = ticket_update.assigned_agent
        
        if ticket_update.resolution:
            db_ticket.resolution = ticket_update.resolution
        
        db_ticket.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_ticket)
        return Ticket.model_validate(db_ticket)
    
    @staticmethod
    def delete_ticket(db: Session, ticket_id: int) -> bool:
        """Delete a ticket."""
        db_ticket = db.query(TicketDB).filter(TicketDB.id == ticket_id).first()
        if not db_ticket:
            return False
        db.delete(db_ticket)
        db.commit()
        return True

