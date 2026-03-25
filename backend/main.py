"""
Main entry point for PaperMonitorSite backend
"""

import asyncio
import uvicorn
from config.settings import settings
from config.database import init_db


def main():
    """Initialize and start the application"""
    # Initialize database
    print("Initializing database...")
    init_db()
    print("Database initialized successfully!")

    # Start FastAPI server
    print(f"Starting FastAPI server on {settings.api_host}:{settings.api_port}")
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )


if __name__ == "__main__":
    main()
