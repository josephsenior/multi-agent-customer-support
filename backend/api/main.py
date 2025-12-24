"""
FastAPI main application.
"""

import os
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware import Middleware
from starlette.types import ASGIApp
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi import FastAPI as _FastAPI
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from fastapi.middleware.asyncexitstack import AsyncExitStackMiddleware

from ..database.database import get_db, init_db
from ..models.conversation import Conversation
from ..models.ticket import Ticket, TicketCreate, TicketUpdate
from ..services.conversation_service import ConversationService
from ..services.support_service import SupportService
from ..services.ticket_service import TicketService

# Initialize FastAPI app
middleware = [
    (
        CORSMiddleware,
        {
            "allow_origins": ["*"],  # In production, specify actual origins
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"],
        },
    )
]

app = FastAPI(
    title="Customer Support Agent API",
    description="Multi-agent customer support system using CrewAI",
    version="1.0.0",
    middleware=middleware,
)


# Compatibility patch: make FastAPI.build_middleware_stack accept both
# 2-element (cls, options) and 3-element (cls, args, kwargs) middleware items
def _patched_build_middleware_stack(self) -> "ASGIApp":
    debug = self.debug
    error_handler = None
    exception_handlers = {}

    for key, value in self.exception_handlers.items():
        if key in (500, Exception):
            error_handler = value
        else:
            exception_handlers[key] = value

    middleware = (
        [Middleware(ServerErrorMiddleware, handler=error_handler, debug=debug)]
        + self.user_middleware
        + [
            Middleware(
                ExceptionMiddleware, handlers=exception_handlers, debug=debug
            ),
            Middleware(AsyncExitStackMiddleware),
        ]
    )

    app = self.router
    for item in reversed(middleware):
        parts = tuple(item)
        if len(parts) == 2:
            cls, options = parts
            app = cls(app=app, **(options or {}))
        elif len(parts) == 3:
            cls, args, kwargs = parts
            app = cls(app=app, *args, **(kwargs or {}))
        else:
            raise ValueError("Unsupported middleware format")
    return app


_FastAPI.build_middleware_stack = _patched_build_middleware_stack

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    init_db()

# Lazy initialization of support service
_support_service = None

def get_support_service():
    """Get or create support service instance."""
    global _support_service
    if _support_service is None:
        _support_service = SupportService()
    return _support_service


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Customer Support Agent API", "version": "1.0.0"}


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Ticket endpoints
@app.post("/api/tickets", response_model=Ticket)
async def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db)):
    """Create a new support ticket."""
    return TicketService.create_ticket(db, ticket)


@app.get("/api/tickets", response_model=List[Ticket])
async def get_tickets(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all tickets."""
    return TicketService.get_all_tickets(db, skip=skip, limit=limit)


@app.get("/api/tickets/{ticket_id}", response_model=Ticket)
async def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Get a specific ticket."""
    ticket = TicketService.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.get("/api/tickets/customer/{customer_id}", response_model=List[Ticket])
async def get_customer_tickets(customer_id: str, db: Session = Depends(get_db)):
    """Get all tickets for a customer."""
    return TicketService.get_tickets_by_customer(db, customer_id)


@app.patch("/api/tickets/{ticket_id}", response_model=Ticket)
async def update_ticket(
    ticket_id: int,
    ticket_update: TicketUpdate,
    db: Session = Depends(get_db)
):
    """Update a ticket."""
    ticket = TicketService.update_ticket(db, ticket_id, ticket_update)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.delete("/api/tickets/{ticket_id}")
async def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Delete a ticket."""
    success = TicketService.delete_ticket(db, ticket_id)
    if not success:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"message": "Ticket deleted successfully"}


# Conversation endpoints
@app.post("/api/conversations", response_model=Conversation)
async def create_conversation(
    customer_id: str,
    ticket_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Create a new conversation."""
    return ConversationService.create_conversation(db, customer_id, ticket_id)


@app.get("/api/conversations/{conversation_id}", response_model=Conversation)
async def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """Get a conversation with all messages."""
    conversation = ConversationService.get_conversation(db, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@app.get("/api/conversations/ticket/{ticket_id}", response_model=Conversation)
async def get_conversation_by_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Get conversation for a ticket."""
    conversation = ConversationService.get_conversation_by_ticket(db, ticket_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


# Support endpoints
class MessageRequest(BaseModel):
    customer_id: str
    message: str
    conversation_id: Optional[int] = None
    ticket_id: Optional[int] = None
    priority: str = "medium"

@app.post("/api/support/message")
async def handle_message(
    request: MessageRequest,
    db: Session = Depends(get_db)
):
    """Handle a customer message and get agent response."""
    try:
        support_service = get_support_service()
        result = support_service.handle_customer_message(
            db=db,
            customer_id=request.customer_id,
            message=request.message,
            conversation_id=request.conversation_id,
            ticket_id=request.ticket_id,
            priority=request.priority
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/support/ticket")
async def create_ticket_and_start_conversation(
    customer_id: str,
    subject: str,
    description: str,
    priority: str = "medium",
    db: Session = Depends(get_db)
):
    """Create a ticket and start a conversation."""
    # Create ticket
    ticket = TicketService.create_ticket(
        db,
        TicketCreate(
            customer_id=customer_id,
            subject=subject,
            description=description,
            priority=priority
        )
    )
    
    # Handle initial message
    support_service = get_support_service()
    result = support_service.handle_customer_message(
        db=db,
        customer_id=customer_id,
        message=description,
        ticket_id=ticket.id,
        priority=priority
    )
    
    return {
        "ticket": ticket,
        "conversation": result
    }


# Serve static files and frontend
try:
    frontend_path = os.path.join(os.path.dirname(__file__), "../../frontend")
    if os.path.exists(frontend_path):
        app.mount("/static", StaticFiles(directory=os.path.join(frontend_path, "static")), name="static")
except Exception:
    pass  # Frontend might not exist yet


@app.get("/chat", response_class=HTMLResponse)
async def chat_page():
    """Serve the chat interface."""
    html_path = os.path.join(os.path.dirname(__file__), "../../frontend/templates/chat.html")
    if os.path.exists(html_path):
        with open(html_path, "r") as f:
            return f.read()
    return "<h1>Chat interface coming soon</h1>"

