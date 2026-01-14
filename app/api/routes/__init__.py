"""API Routes Module.

Contains all API route modules for the HR Resume Screening System.
"""

from app.api.routes.hr import router as hr_router
from app.api.routes.auth import router as auth_router
from app.api.routes.history import router as history_router

__all__ = [
    "hr_router",
    "auth_router",
    "history_router",
]

