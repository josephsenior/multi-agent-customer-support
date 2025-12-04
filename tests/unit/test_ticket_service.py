"""
Unit tests for TicketService.
"""

import pytest
from datetime import datetime
from backend.services.ticket_service import TicketService
from backend.models.ticket import TicketCreate, TicketUpdate, TicketStatus, TicketPriority


def test_create_ticket(db_session, sample_ticket_data):
    """Test creating a new ticket."""
    ticket_data = TicketCreate(**sample_ticket_data)
    ticket = TicketService.create_ticket(db_session, ticket_data)
    
    assert ticket.id is not None
    assert ticket.customer_id == sample_ticket_data["customer_id"]
    assert ticket.subject == sample_ticket_data["subject"]
    assert ticket.description == sample_ticket_data["description"]
    assert ticket.status == TicketStatus.OPEN
    assert ticket.priority == TicketPriority.MEDIUM
    assert ticket.created_at is not None


def test_get_ticket(db_session, sample_ticket_data):
    """Test retrieving a ticket by ID."""
    # Create a ticket first
    ticket_data = TicketCreate(**sample_ticket_data)
    created_ticket = TicketService.create_ticket(db_session, ticket_data)
    
    # Retrieve it
    retrieved_ticket = TicketService.get_ticket(db_session, created_ticket.id)
    
    assert retrieved_ticket is not None
    assert retrieved_ticket.id == created_ticket.id
    assert retrieved_ticket.customer_id == created_ticket.customer_id


def test_get_nonexistent_ticket(db_session):
    """Test retrieving a non-existent ticket."""
    ticket = TicketService.get_ticket(db_session, 99999)
    assert ticket is None


def test_get_tickets_by_customer(db_session, sample_ticket_data):
    """Test retrieving all tickets for a customer."""
    customer_id = sample_ticket_data["customer_id"]
    
    # Create multiple tickets
    for i in range(3):
        ticket_data = TicketCreate(
            customer_id=customer_id,
            subject=f"Test Issue {i}",
            description=f"Description {i}",
            priority="medium"
        )
        TicketService.create_ticket(db_session, ticket_data)
    
    # Retrieve all tickets for customer
    tickets = TicketService.get_tickets_by_customer(db_session, customer_id)
    
    assert len(tickets) == 3
    assert all(t.customer_id == customer_id for t in tickets)


def test_get_all_tickets(db_session, sample_ticket_data):
    """Test retrieving all tickets."""
    # Create multiple tickets
    for i in range(5):
        ticket_data = TicketCreate(
            customer_id=f"customer_{i}",
            subject=f"Test Issue {i}",
            description=f"Description {i}",
            priority="medium"
        )
        TicketService.create_ticket(db_session, ticket_data)
    
    # Retrieve all tickets
    tickets = TicketService.get_all_tickets(db_session)
    
    assert len(tickets) == 5


def test_update_ticket(db_session, sample_ticket_data):
    """Test updating a ticket."""
    # Create a ticket
    ticket_data = TicketCreate(**sample_ticket_data)
    ticket = TicketService.create_ticket(db_session, ticket_data)
    
    # Update it
    update_data = TicketUpdate(
        status=TicketStatus.IN_PROGRESS,
        priority=TicketPriority.HIGH,
        assigned_agent="agent_001"
    )
    updated_ticket = TicketService.update_ticket(db_session, ticket.id, update_data)
    
    assert updated_ticket.status == TicketStatus.IN_PROGRESS
    assert updated_ticket.priority == TicketPriority.HIGH
    assert updated_ticket.assigned_agent == "agent_001"


def test_update_ticket_to_resolved(db_session, sample_ticket_data):
    """Test updating a ticket to resolved status."""
    # Create a ticket
    ticket_data = TicketCreate(**sample_ticket_data)
    ticket = TicketService.create_ticket(db_session, ticket_data)
    
    # Update to resolved
    update_data = TicketUpdate(
        status=TicketStatus.RESOLVED,
        resolution="Issue has been resolved"
    )
    updated_ticket = TicketService.update_ticket(db_session, ticket.id, update_data)
    
    assert updated_ticket.status == TicketStatus.RESOLVED
    assert updated_ticket.resolution == "Issue has been resolved"
    assert updated_ticket.resolved_at is not None


def test_delete_ticket(db_session, sample_ticket_data):
    """Test deleting a ticket."""
    # Create a ticket
    ticket_data = TicketCreate(**sample_ticket_data)
    ticket = TicketService.create_ticket(db_session, ticket_data)
    
    # Delete it
    success = TicketService.delete_ticket(db_session, ticket.id)
    assert success is True
    
    # Verify it's deleted
    deleted_ticket = TicketService.get_ticket(db_session, ticket.id)
    assert deleted_ticket is None


def test_delete_nonexistent_ticket(db_session):
    """Test deleting a non-existent ticket."""
    success = TicketService.delete_ticket(db_session, 99999)
    assert success is False

