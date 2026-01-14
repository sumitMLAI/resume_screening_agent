"""
HR Resume Screening System - FastAPI Application.

Enterprise-Grade Multi-Agent AI System for HR Resume Screening
with User Management.
"""

import sys
import os

# Add the parent directory to sys.path to enable absolute imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth import router as auth_router
from app.api.routes.history import router as history_router
from app.api.routes.hr import router as hr_router
from app.config.config import get_config
from app.database.db import close_db, init_db
from app.llm.grok_client import get_groq_client, reset_groq_client
from app.memory.shared_state import get_state_manager, reset_state_manager


__all__ = ["app"]


@asynccontextmanager
async def lifespan(app: FastAPI) -> Any:
    """Application lifespan manager for startup and shutdown events."""
    config = get_config()
    config.load_env_file()

    print("=" * 60)
    print("HR Resume Screening System - Starting Up")
    print("=" * 60)

    # Check for required environment variables
    if not config.groq.is_configured:
        print("WARNING: GROQ_API_KEY not set. Mock mode will be used.")
    else:
        print(f"Groq API configured with model: {config.groq.model}")

    # Check MongoDB configuration
    if config.mongodb.is_configured:
        print(f"MongoDB configured: {config.mongodb.database_name}")
    else:
        print("WARNING: MONGO_URI not set. User management won't work.")

    # Initialize services
    try:
        get_state_manager()
        get_groq_client()

        # Initialize database
        if config.mongodb.is_configured:
            try:
                init_db()
            except Exception as e:
                print(f"Database initialization warning: {e}")
                print("User management features may not work without MongoDB")

        print("All services initialized successfully")
    except Exception as e:
        print(f"Service initialization warning: {e}")

    print("=" * 60)
    print("Application ready at http://localhost:8000")
    print("API Documentation at http://localhost:8000/docs")
    print("=" * 60)

    yield

    # Shutdown
    print("\nShutting down HR Resume Screening System...")
    close_db()
    reset_state_manager()
    reset_groq_client()
    print("All services stopped")


# Create FastAPI application
app = FastAPI(
    title="HR Resume Screening API",
    description=(
        "Enterprise-Grade Multi-Agent AI System for HR Resume "
        "Screening with User Management"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(hr_router)
app.include_router(auth_router)
app.include_router(history_router)


@app.get("/", response_model=Dict[str, Any])
async def root() -> Dict[str, Any]:
    """Root endpoint with API information."""
    return {
        "name": "HR Resume Screening System",
        "version": "1.0.0",
        "description": (
            "Enterprise-Grade Multi-Agent AI System for HR Resume "
            "Screening with User Management"
        ),
        "endpoints": {
            "register": "POST /api/auth/register",
            "login": "POST /api/auth/login",
            "refresh": "POST /api/auth/refresh",
            "forgot_password": "POST /api/auth/forgot-password",
            "reset_password": "POST /api/auth/reset-password",
            "profile": "GET /api/auth/me",
            "my_history": "GET /api/history/my-history",
            "recent_screenings": "GET /api/history/recent",
            "history_count": "GET /api/history/count",
            "screen": "POST /api/hr/screen",
            "screen_authenticated": "POST /api/hr/screen/authenticated",
            "screen_pdf": "POST /api/hr/screen/pdf",
            "screen_pdf_authenticated": "POST /api/hr/screen/pdf/authenticated",
            "screen_mock": "POST /api/hr/screen/mock",
            "test": "POST /api/hr/test",
            "health": "GET /api/hr/health",
            "docs": "GET /docs",
        },
    }


@app.get("/info", response_model=Dict[str, Any])
async def info() -> Dict[str, Any]:
    """Detailed API information."""
    return {
        "system": "HR Resume Screening Multi-Agent System",
        "version": "1.0.0",
        "architecture": "Hierarchical Multi-Agent Design",
        "features": {
            "authentication": "JWT-based user authentication",
            "user_management": (
                "User registration, login, and profile management"
            ),
            "history_tracking": "Track last 3 screening records per user",
            "password_reset": "Forgot password with email reset links",
        },
        "agents": {
            "parent": "HR Manager - Orchestrates child agents",
            "children": [
                "Skill Matching Agent",
                "Experience Scoring Agent",
                "Project Relevance Agent",
                "Bias Detection Agent",
            ],
        },
        "model": "llama-3.3-70b-versatile",
        "api_provider": "Groq (xAI)",
        "supported_formats": {
            "text": "POST /api/hr/screen",
            "pdf": "POST /api/hr/screen/pdf",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )

