"""
Unit tests for ConversationService.
"""

import pytest
from backend.services.conversation_service import ConversationService
from backend.models.conversation import MessageCreate


def test_create_conversation(db_session):
    """Test creating a new conversation."""
    customer_id = "test_customer_001"
    conversation = ConversationService.create_conversation(db_session, customer_id)
    
    assert conversation.id is not None
    assert conversation.customer_id == customer_id
    assert conversation.ticket_id is None
    assert conversation.created_at is not None


def test_create_conversation_with_ticket(db_session, sample_ticket_data):
    """Test creating a conversation with a ticket."""
    from backend.services.ticket_service import TicketService
    from backend.models.ticket import TicketCreate
    
    # Create a ticket first
    ticket = TicketService.create_ticket(db_session, TicketCreate(**sample_ticket_data))
    
    # Create conversation with ticket
    conversation = ConversationService.create_conversation(
        db_session,
        sample_ticket_data["customer_id"],
        ticket_id=ticket.id
    )
    
    assert conversation.ticket_id == ticket.id


def test_get_conversation(db_session):
    """Test retrieving a conversation."""
    # Create a conversation
    conversation = ConversationService.create_conversation(
        db_session,
        "test_customer_001"
    )
    
    # Retrieve it
    retrieved = ConversationService.get_conversation(db_session, conversation.id)
    
    assert retrieved is not None
    assert retrieved.id == conversation.id
    assert retrieved.customer_id == conversation.customer_id


def test_add_message(db_session):
    """Test adding a message to a conversation."""
    # Create a conversation
    conversation = ConversationService.create_conversation(
        db_session,
        "test_customer_001"
    )
    
    # Add a message
    message_data = MessageCreate(
        conversation_id=conversation.id,
        role="user",
        content="Hello, I need help"
    )
    message = ConversationService.add_message(db_session, message_data)
    
    assert message.id is not None
    assert message.conversation_id == conversation.id
    assert message.role == "user"
    assert message.content == "Hello, I need help"


def test_get_messages(db_session):
    """Test retrieving messages from a conversation."""
    # Create a conversation
    conversation = ConversationService.create_conversation(
        db_session,
        "test_customer_001"
    )
    
    # Add multiple messages
    messages_to_add = [
        ("user", "Hello"),
        ("assistant", "Hi, how can I help?"),
        ("user", "I need assistance")
    ]
    
    for role, content in messages_to_add:
        message_data = MessageCreate(
            conversation_id=conversation.id,
            role=role,
            content=content
        )
        ConversationService.add_message(db_session, message_data)
    
    # Retrieve messages
    messages = ConversationService.get_messages(db_session, conversation.id)
    
    assert len(messages) == 3
    assert messages[0].role == "user"
    assert messages[0].content == "Hello"
    assert messages[1].role == "assistant"


def test_get_conversation_by_ticket(db_session, sample_ticket_data):
    """Test retrieving conversation by ticket ID."""
    from backend.services.ticket_service import TicketService
    from backend.models.ticket import TicketCreate
    
    # Create a ticket
    ticket = TicketService.create_ticket(db_session, TicketCreate(**sample_ticket_data))
    
    # Create conversation with ticket
    conversation = ConversationService.create_conversation(
        db_session,
        sample_ticket_data["customer_id"],
        ticket_id=ticket.id
    )
    
    # Retrieve by ticket
    retrieved = ConversationService.get_conversation_by_ticket(db_session, ticket.id)
    
    assert retrieved is not None
    assert retrieved.id == conversation.id
    assert retrieved.ticket_id == ticket.id

