"""
Main entry point for the application.
"""

import uvicorn
from .api.main import app

if __name__ == "__main__":
    uvicorn.run(
        "backend.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

