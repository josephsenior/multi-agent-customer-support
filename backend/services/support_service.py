"""
Support service that integrates CrewAI agents with the database.
"""

from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from ..agents.crew_manager import CrewManager
from ..models.ticket import Ticket, TicketPriority
from ..models.conversation import MessageCreate
from ..services.conversation_service import ConversationService
from ..services.ticket_service import TicketService


class SupportService:
    """Service that handles customer support using CrewAI agents."""
    
    def __init__(self):
        """Initialize the support service."""
        self.crew_manager = CrewManager()
    
    def handle_customer_message(
        self,
        db: Session,
        customer_id: str,
        message: str,
        conversation_id: Optional[int] = None,
        ticket_id: Optional[int] = None,
        priority: str = "medium"
    ) -> Dict[str, Any]:
        """
        Handle a customer message and get agent response.
        
        Args:
            db: Database session
            customer_id: Customer identifier
            message: Customer's message
            conversation_id: Existing conversation ID (optional)
            ticket_id: Associated ticket ID (optional)
            priority: Message priority
            
        Returns:
            Dictionary with response and metadata
        """
        # Get or create conversation
        if conversation_id:
            conversation = ConversationService.get_conversation(db, conversation_id)
        elif ticket_id:
            conversation = ConversationService.get_conversation_by_ticket(db, ticket_id)
            if not conversation:
                conversation = ConversationService.create_conversation(db, customer_id, ticket_id)
        else:
            conversation = ConversationService.create_conversation(db, customer_id, ticket_id)
        
        # Add customer message
        customer_msg = ConversationService.add_message(
            db,
            MessageCreate(
                conversation_id=conversation.id,
                role="user",
                content=message
            )
        )
        
        # Get context from conversation history
        context = self._build_context(db, conversation.id, ticket_id)
        
        # Get agent response
        result = self.crew_manager.process_inquiry(
            customer_message=message,
            context=context,
            priority=priority
        )
        
        # Determine which agent responded
        agent_name = result.get("agent", "support_agent")
        
        # Add agent response
        agent_msg = ConversationService.add_message(
            db,
            MessageCreate(
                conversation_id=conversation.id,
                role="assistant",
                content=result["response"],
                agent_name=agent_name
            )
        )
        
        # Update ticket if exists
        if ticket_id:
            ticket = TicketService.get_ticket(db, ticket_id)
            if ticket and ticket.status.value == "open":
                from ..models.ticket import TicketUpdate, TicketStatus
                TicketService.update_ticket(
                    db,
                    ticket_id,
                    TicketUpdate(status=TicketStatus.IN_PROGRESS)
                )
        
        return {
            "conversation_id": conversation.id,
            "response": result["response"],
            "agent": agent_name,
            "agents_used": result.get("agents_used", [])
        }
    
    def _build_context(
        self,
        db: Session,
        conversation_id: int,
        ticket_id: Optional[int]
    ) -> Dict[str, Any]:
        """Build context from conversation history and ticket."""
        context = {
            "conversation_history": []
        }
        
        # Get conversation messages
        messages = ConversationService.get_messages(db, conversation_id)
        for msg in messages[:-1]:  # Exclude the current message
            context["conversation_history"].append({
                "role": msg.role,
                "content": msg.content,
                "agent": msg.agent_name
            })
        
        # Get ticket info if available
        if ticket_id:
            ticket = TicketService.get_ticket(db, ticket_id)
            if ticket:
                context["ticket"] = {
                    "id": ticket.id,
                    "subject": ticket.subject,
                    "status": ticket.status.value,
                    "priority": ticket.priority.value
                }
        
        return context

