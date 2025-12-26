"""
Conversation service for managing conversations and messages.
"""

from typing import List, Optional

from sqlalchemy.orm import Session

from ..models.conversation import (
    Conversation,
    ConversationDB,
    Message,
    MessageCreate,
    MessageDB,
)


class ConversationService:
    """Service for conversation management."""

    @staticmethod
    def create_conversation(
        db: Session, customer_id: str, ticket_id: Optional[int] = None
    ) -> Conversation:
        """Create a new conversation."""
        db_conv = ConversationDB(customer_id=customer_id, ticket_id=ticket_id)
        db.add(db_conv)
        db.commit()
        db.refresh(db_conv)
        return Conversation.model_validate(db_conv)

    @staticmethod
    def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
        """Get a conversation by ID."""
        db_conv = (
            db.query(ConversationDB)
            .filter(ConversationDB.id == conversation_id)
            .first()
        )
        if not db_conv:
            return None

        # Load messages
        messages = [Message.model_validate(m) for m in db_conv.messages]
        conv = Conversation.model_validate(db_conv)
        conv.messages = messages
        return conv

    @staticmethod
    def get_conversation_by_ticket(
        db: Session, ticket_id: int
    ) -> Optional[Conversation]:
        """Get conversation for a ticket."""
        db_conv = (
            db.query(ConversationDB)
            .filter(ConversationDB.ticket_id == ticket_id)
            .first()
        )
        if not db_conv:
            return None

        messages = [Message.model_validate(m) for m in db_conv.messages]
        conv = Conversation.model_validate(db_conv)
        conv.messages = messages
        return conv

    @staticmethod
    def add_message(db: Session, message_data: MessageCreate) -> Message:
        """Add a message to a conversation."""
        db_message = MessageDB(
            conversation_id=message_data.conversation_id,
            role=message_data.role,
            content=message_data.content,
            agent_name=message_data.agent_name,
        )
        db.add(db_message)

        # Update conversation timestamp
        db_conv = (
            db.query(ConversationDB)
            .filter(ConversationDB.id == message_data.conversation_id)
            .first()
        )
        if db_conv:
            from datetime import datetime

            db_conv.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(db_message)
        return Message.model_validate(db_message)

    @staticmethod
    def get_messages(db: Session, conversation_id: int) -> List[Message]:
        """Get all messages for a conversation."""
        db_messages = (
            db.query(MessageDB)
            .filter(MessageDB.conversation_id == conversation_id)
            .order_by(MessageDB.created_at)
            .all()
        )
        return [Message.model_validate(m) for m in db_messages]
