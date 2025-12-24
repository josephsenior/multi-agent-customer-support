# Quick Start Guide

Get the Multi-Agent Customer Support System up and running in minutes.

## Prerequisites

Make sure you have:
- Python 3.8 or higher installed
- An Gemini API key
- pip package manager

## Installation Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Key

```bash
# Linux/Mac
export GEMINI_API_KEY="your-api-key-here"

# Windows PowerShell
$env:GEMINI_API_KEY="your-api-key-here"
```

Or create a `.env` file in the project root:
```
GEMINI_API_KEY=your-api-key-here
```

### 3. Start the Server

```bash
python main.py
```

You should see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 4. Open the Web Interface

Open your browser and go to:
```
http://localhost:8000/chat
```

## Using the System

### Web Interface

1. Enter your customer ID (or use the default `customer_001`)
2. Type your message in the input box
3. Click "Send" or press Enter
4. Wait for the AI agent to respond
5. Continue the conversation

### API Usage

#### Send a Message

```python
import requests

response = requests.post(
    "http://localhost:8000/api/support/message",
    json={
        "customer_id": "customer_001",
        "message": "I need help with my account",
        "priority": "medium"
    }
)

print(response.json())
```

#### Create a Ticket

```python
import requests

response = requests.post(
    "http://localhost:8000/api/tickets",
    json={
        "customer_id": "customer_001",
        "subject": "Account Issue",
        "description": "I cannot log into my account",
        "priority": "high"
    }
)

print(response.json())
```

## Understanding Agent Behavior

### Standard Inquiries

For normal questions, the **Support Agent** will respond. This agent is friendly, helpful, and handles general customer service inquiries.

### Technical Issues

If your message contains technical keywords (error, bug, crash, install, configure, api, database, server), the system may route to the **Technical Agent** for deeper analysis.

### High Priority Issues

When you set priority to "high" or "urgent", the **Escalation Agent** coordinates multiple agents to ensure the best possible response.

### Quality Assurance

The **QA Agent** reviews responses to ensure they meet quality standards for accuracy, completeness, and professionalism.

## Tips

1. **Be specific**: The more details you provide, the better the agents can help
2. **Use appropriate priority**: High priority issues get more agent attention
3. **Check conversation history**: The system maintains context across messages
4. **Try different types of questions**: See how different agents respond

## Troubleshooting

### "Gemini API key is required"

Make sure you've set the `GEMINI_API_KEY` environment variable or it's in your `.env` file.

### "Module not found" errors

Make sure you've installed all dependencies:
```bash
pip install -r requirements.txt
```

### Database errors

The database is created automatically on first run. If you encounter issues, you can delete `customer_support.db` and restart the server.

### Port already in use

If port 8000 is already in use, you can change it:
```bash
uvicorn backend.api.main:app --port 8001
```

## Next Steps

- Explore the API documentation at `http://localhost:8000/docs`
- Try creating tickets and conversations programmatically
- Customize agent prompts for your specific use case
- Review the conversation history in the database

Happy supporting!


