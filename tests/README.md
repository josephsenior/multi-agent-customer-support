# Test Suite

Comprehensive test suite for the Multi-Agent Customer Support System.

## Test Results

**Status: All tests passing**

- **Total Tests**: 28
- **Passed**: 28
- **Failed**: 0
- **Coverage**: Unit tests and integration tests

## Test Structure

### Unit Tests

#### Ticket Service Tests (`test_ticket_service.py`)
- Create ticket
- Get ticket by ID
- Get non-existent ticket
- Get tickets by customer
- Get all tickets
- Update ticket
- Update ticket to resolved
- Delete ticket
- Delete non-existent ticket

#### Conversation Service Tests (`test_conversation_service.py`)
- Create conversation
- Create conversation with ticket
- Get conversation
- Add message
- Get messages
- Get conversation by ticket

#### API Endpoint Tests (`test_api_endpoints.py`)
- Root endpoint
- Health check
- Create ticket via API
- Get ticket via API
- Get non-existent ticket
- Get all tickets
- Update ticket via API
- Delete ticket via API
- Create conversation via API
- Get conversation via API
- Chat page endpoint

### Integration Tests

#### Support Flow Tests (`test_support_flow.py`)
- Complete support flow (ticket creation to agent response)
- Conversation with multiple messages

## Running Tests

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test File

```bash
pytest tests/unit/test_ticket_service.py -v
```

### Run Specific Test

```bash
pytest tests/unit/test_ticket_service.py::test_create_ticket -v
```

### Run with Coverage

```bash
pytest tests/ --cov=backend --cov-report=html
```

## Test Configuration

Tests use:
- **Test Database**: SQLite in-memory database (separate from production)
- **Mocking**: CrewAI agents are mocked to avoid API calls during testing
- **Fixtures**: Reusable test data and database sessions

## Test Fixtures

- `db_session`: Fresh database session for each test
- `client`: FastAPI test client
- `sample_ticket_data`: Sample ticket data
- `sample_message_data`: Sample message data
- `mock_crew_manager`: Mocked CrewManager for integration tests

## Notes

- Tests use a separate test database to avoid affecting production data
- CrewAI agents are mocked in integration tests to avoid Gemini API calls
- All database operations are rolled back after each test
- Tests are designed to be fast and independent


