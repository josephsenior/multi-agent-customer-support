"""
Integration tests for the complete support flow.
"""

from unittest.mock import MagicMock, patch

import pytest

from backend.models.ticket import TicketCreate
from backend.services.support_service import SupportService
from backend.services.ticket_service import TicketService


@pytest.fixture
def mock_crew_manager():
    """Mock CrewManager to avoid actual API calls."""
    with patch('backend.services.support_service.CrewManager') as mock:
        mock_instance = MagicMock()
        mock_instance.process_inquiry.return_value = {
            "response": "This is a test response from the agent",
            "agent": "support_agent",
            "agents_used": ["support_agent"]
        }
        mock.return_value = mock_instance
        yield mock_instance


def test_complete_support_flow(db_session, mock_crew_manager):
    """Test the complete flow from ticket creation to agent response."""
    # Create a ticket
    ticket_data = TicketCreate(
        customer_id="test_customer_001",
        subject="Test Issue",
        description="I need help with my account",
        priority="medium"
    )
    ticket = TicketService.create_ticket(db_session, ticket_data)
    
    # Initialize support service
    support_service = SupportService()
    
    # Handle customer message
    result = support_service.handle_customer_message(
        db=db_session,
        customer_id="test_customer_001",
        message="I need help with my account",
        ticket_id=ticket.id,
        priority="medium"
    )
    
    # Verify results
    assert result["conversation_id"] is not None
    assert result["response"] is not None
    assert result["agent"] is not None
    
    # Verify ticket was updated
    updated_ticket = TicketService.get_ticket(db_session, ticket.id)
    assert updated_ticket.status == "in_progress"


def test_conversation_with_multiple_messages(db_session, mock_crew_manager):
    """Test a conversation with multiple back-and-forth messages."""
    from backend.services.conversation_service import ConversationService
    
    support_service = SupportService()
    customer_id = "test_customer_001"
    
    # First message
    result1 = support_service.handle_customer_message(
        db=db_session,
        customer_id=customer_id,
        message="Hello, I need help",
        priority="medium"
    )
    
    conversation_id = result1["conversation_id"]
    
    # Second message
    result2 = support_service.handle_customer_message(
        db=db_session,
        customer_id=customer_id,
        message="Can you tell me more?",
        conversation_id=conversation_id,
        priority="medium"
    )
    
    # Verify same conversation
    assert result2["conversation_id"] == conversation_id
    
    # Verify messages are stored
    conversation = ConversationService.get_conversation(db_session, conversation_id)
    assert len(conversation.messages) == 4  # 2 user + 2 assistant messages

