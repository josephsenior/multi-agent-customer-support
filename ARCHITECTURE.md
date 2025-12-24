# Architecture Documentation

## System Overview

The Multi-Agent Customer Support System is built using CrewAI for agent orchestration and FastAPI for the backend API. The architecture follows a clean separation of concerns with distinct layers for agents, services, API, and data persistence.

## Architecture Layers

### 1. Agent Layer (CrewAI)

The agent layer consists of specialized CrewAI agents, each with a specific role:

#### Support Agent
- **Role**: Customer Support Representative
- **Responsibilities**: First-line support, general inquiries, friendly communication
- **Delegation**: Can delegate to technical specialists

#### Technical Agent
- **Role**: Technical Support Specialist
- **Responsibilities**: Complex technical issues, troubleshooting, detailed solutions
- **Delegation**: Does not delegate (end of technical chain)

#### Escalation Agent
- **Role**: Escalation Manager
- **Responsibilities**: High-priority issues, coordination, executive responses
- **Delegation**: Can coordinate multiple agents

#### QA Agent
- **Role**: Quality Assurance Specialist
- **Responsibilities**: Review responses, ensure quality and accuracy
- **Delegation**: Does not delegate

### 2. Service Layer

Business logic is handled in the service layer:

#### SupportService
- Integrates CrewAI agents with the database
- Handles message routing and agent selection
- Manages conversation context

#### TicketService
- CRUD operations for tickets
- Ticket status management
- Customer ticket queries

#### ConversationService
- Conversation management
- Message storage and retrieval
- Conversation history

### 3. API Layer (FastAPI)

RESTful API endpoints for:
- Ticket management
- Conversation management
- Support message handling
- Web interface serving

### 4. Data Layer

SQLite database (can be upgraded to PostgreSQL) with tables for:
- Tickets
- Conversations
- Messages

## Data Flow

### Message Handling Flow

```
Customer Message
    ↓
FastAPI Endpoint (/api/support/message)
    ↓
SupportService.handle_customer_message()
    ↓
    ├─→ ConversationService (get/create conversation)
    ├─→ Add customer message to database
    ├─→ Build context from history
    ↓
CrewManager.process_inquiry()
    ↓
    ├─→ Determine priority/complexity
    ├─→ Select appropriate agent(s)
    ├─→ Create CrewAI tasks
    ├─→ Execute crew
    ↓
Agent Response
    ↓
    ├─→ Add response to database
    ├─→ Update ticket status (if applicable)
    ↓
Return to customer
```

### Agent Selection Logic

```
Priority/Complexity Check
    ↓
    ├─→ High/Urgent → Escalation Agent (coordinates multiple agents)
    ├─→ Technical keywords → Technical Agent
    └─→ Standard → Support Agent
    ↓
CrewAI Execution
    ↓
Response Generation
```

## Database Schema

### Tickets Table
- id (Primary Key)
- customer_id
- subject
- description
- status (enum: open, in_progress, escalated, resolved, closed)
- priority (enum: low, medium, high, urgent)
- assigned_agent
- created_at
- updated_at
- resolved_at
- resolution

### Conversations Table
- id (Primary Key)
- ticket_id (Foreign Key, nullable)
- customer_id
- created_at
- updated_at

### Messages Table
- id (Primary Key)
- conversation_id (Foreign Key)
- role (user, assistant, system, agent)
- content
- agent_name (which agent responded)
- created_at

## CrewAI Integration

### Crew Structure

Crews are created dynamically based on the inquiry:

**Standard Crew:**
- Support Agent
- QA Agent (optional)

**Escalated Crew:**
- Support Agent (initial assessment)
- Technical Agent (technical analysis)
- Escalation Agent (coordination and final response)
- QA Agent (optional)

### Task Delegation

CrewAI handles task delegation automatically. Agents can delegate tasks to other agents based on their capabilities and the task requirements.

## API Design

### RESTful Endpoints

All endpoints follow REST conventions:
- GET for retrieval
- POST for creation
- PATCH for updates
- DELETE for deletion

### Response Format

All API responses are JSON with consistent structure:
```json
{
  "data": {...},
  "message": "Success",
  "status": "ok"
}
```

## Frontend Architecture

### Web Interface

Simple HTML/JavaScript frontend that:
- Communicates with FastAPI backend via REST API
- Maintains conversation state in browser
- Provides real-time chat interface
- Handles customer ID management

### Future: WebSocket Support

Planned WebSocket implementation for:
- Real-time bidirectional communication
- Server push notifications
- Live agent status updates

## Error Handling

### API Errors

- 400: Bad Request (invalid input)
- 404: Not Found (resource doesn't exist)
- 500: Internal Server Error (server-side issues)

### Agent Errors

- Graceful fallback to simpler agent
- Error messages logged
- User-friendly error responses

## Security Considerations

### API Security

- CORS configured (should be restricted in production)
- Input validation via Pydantic models
- SQL injection prevention via SQLAlchemy ORM

### Data Privacy

- Customer data stored securely
- Conversation history maintained
- Ticket data persisted

## Performance Considerations

### Database

- SQLite for development (fast, simple)
- PostgreSQL for production (scalable, concurrent)

### Agent Execution

- CrewAI handles agent execution efficiently
- Tasks can run in parallel when possible
- Response caching could be added

## Scalability

### Horizontal Scaling

- Stateless API design allows multiple instances
- Database can be moved to external service
- Load balancer can distribute requests

### Vertical Scaling

- More powerful models for better responses
- Larger database for more history
- More agents for specialized domains

## Future Enhancements

1. **WebSocket Support**: Real-time bidirectional communication
2. **Agent Analytics**: Track which agents perform best
3. **Custom Training**: Fine-tune agents for specific domains
4. **Multi-language**: Support for multiple languages
5. **Voice Interface**: Voice input/output support
6. **Integration**: Connect with external ticketing systems
7. **Advanced Routing**: ML-based agent selection
8. **Sentiment Analysis**: Detect customer sentiment

## Dependencies

- **CrewAI**: Multi-agent framework
- **FastAPI**: Web framework
- **SQLAlchemy**: ORM
- **Pydantic**: Data validation
- **Gemini**: LLM provider
- **Uvicorn**: ASGI server

## Deployment

### Development

```bash
python main.py
```

### Production

```bash
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (Future)

Containerization for easy deployment:
- Dockerfile for application
- docker-compose for full stack
- Environment variable configuration


