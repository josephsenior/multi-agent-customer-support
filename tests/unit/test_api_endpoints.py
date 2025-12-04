"""
Unit tests for API endpoints.
"""

import pytest
from backend.models.ticket import TicketCreate, TicketStatus, TicketPriority


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_create_ticket(client, sample_ticket_data):
    """Test creating a ticket via API."""
    response = client.post("/api/tickets", json=sample_ticket_data)
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == sample_ticket_data["customer_id"]
    assert data["subject"] == sample_ticket_data["subject"]
    assert data["status"] == "open"


def test_get_ticket(client, sample_ticket_data):
    """Test retrieving a ticket via API."""
    # Create a ticket first
    create_response = client.post("/api/tickets", json=sample_ticket_data)
    ticket_id = create_response.json()["id"]
    
    # Retrieve it
    response = client.get(f"/api/tickets/{ticket_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == ticket_id


def test_get_nonexistent_ticket(client):
    """Test retrieving a non-existent ticket."""
    response = client.get("/api/tickets/99999")
    assert response.status_code == 404


def test_get_all_tickets(client, sample_ticket_data):
    """Test retrieving all tickets."""
    # Create multiple tickets
    for i in range(3):
        ticket_data = sample_ticket_data.copy()
        ticket_data["subject"] = f"Test Issue {i}"
        client.post("/api/tickets", json=ticket_data)
    
    # Retrieve all
    response = client.get("/api/tickets")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3


def test_update_ticket(client, sample_ticket_data):
    """Test updating a ticket via API."""
    # Create a ticket
    create_response = client.post("/api/tickets", json=sample_ticket_data)
    ticket_id = create_response.json()["id"]
    
    # Update it
    update_data = {
        "status": "in_progress",
        "priority": "high",
        "assigned_agent": "agent_001"
    }
    response = client.patch(f"/api/tickets/{ticket_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    assert data["priority"] == "high"


def test_delete_ticket(client, sample_ticket_data):
    """Test deleting a ticket via API."""
    # Create a ticket
    create_response = client.post("/api/tickets", json=sample_ticket_data)
    ticket_id = create_response.json()["id"]
    
    # Delete it
    response = client.delete(f"/api/tickets/{ticket_id}")
    assert response.status_code == 200
    
    # Verify it's deleted
    get_response = client.get(f"/api/tickets/{ticket_id}")
    assert get_response.status_code == 404


def test_create_conversation(client):
    """Test creating a conversation via API."""
    response = client.post(
        "/api/conversations",
        params={"customer_id": "test_customer_001"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "test_customer_001"


def test_get_conversation(client):
    """Test retrieving a conversation via API."""
    # Create a conversation
    create_response = client.post(
        "/api/conversations",
        params={"customer_id": "test_customer_001"}
    )
    conversation_id = create_response.json()["id"]
    
    # Retrieve it
    response = client.get(f"/api/conversations/{conversation_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == conversation_id


def test_chat_page(client):
    """Test chat page endpoint."""
    response = client.get("/chat")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

