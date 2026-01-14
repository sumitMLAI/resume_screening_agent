"""
User History API Routes.

FastAPI endpoints for user screening history (past 3 records).
"""

from typing import List

from fastapi import APIRouter, Header, HTTPException, status

from app.schemas.user import (
    ScreeningHistoryResponse,
    UserHistoryResponse,
)
from app.services.auth_service import get_auth_service
from app.services.history_service import get_history_service
from app.services.user_service import get_user_service


router = APIRouter(prefix="/api/history", tags=["User History"])

__all__ = ["router"]


def get_current_user_id(authorization: str) -> str:
    """Extract and validate user ID from Authorization header.

    Args:
        authorization: Bearer token header.

    Returns:
        User ID.

    Raises:
        HTTPException: If token is invalid.
    """
    try:
        if not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header format",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = authorization.split(" ")[1]

        # Verify token and get user
        auth_service = get_auth_service()
        user = auth_service.verify_token(token)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user.id

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get("/my-history", response_model=UserHistoryResponse)
async def get_my_history(authorization: str = Header(...)) -> UserHistoryResponse:

    """Get current user's screening history (last 3 records).

    Returns the user's profile along with their last 3 screening records.

    Args:
        authorization: Bearer token header.

    Returns:
        UserHistoryResponse with user info and history.
    """

    try:
        # Get current user ID
        user_id = get_current_user_id(authorization)

        # Get user and history services
        user_service = get_user_service()
        history_service = get_history_service()

        # Get user
        user = user_service.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        user_response = user_service.get_user_response(user)

        # Get history count and records
        total_screenings = history_service.get_history_count(user_id)
        screenings = history_service.get_user_history(user_id, limit=3)

        return UserHistoryResponse(
            user=user_response,
            total_screenings=total_screenings,
            screenings=screenings,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get(
    "/recent",
    response_model=List[ScreeningHistoryResponse],
)
async def get_recent_screenings(
    authorization: str = Header(...),
    limit: int = 3,
) -> List[ScreeningHistoryResponse]:
    """Get recent screening records for current user.

    Args:
        authorization: Bearer token header.
        limit: Maximum number of records (default: 3, max: 10).

    Returns:
        List of screening history responses.
    """
    try:
        # Get current user ID
        user_id = get_current_user_id(authorization)

        # Validate limit
        limit = min(max(1, limit), 10)

        # Get history service
        history_service = get_history_service()

        return history_service.get_user_history(user_id, limit=limit)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/count", response_model=dict)
async def get_history_count(authorization: str = Header(...)) -> dict:
    """Get total screening count for current user.

    Args:
        authorization: Bearer token header.

    Returns:
        Dict with total count.
    """
    try:
        user_id = get_current_user_id(authorization)

        history_service = get_history_service()
        count = history_service.get_history_count(user_id)

        return {"total_screenings": count}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.delete("/clear", response_model=dict)
async def clear_history(authorization: str = Header(...)) -> dict:
    """Clear all screening history for current user.

    Args:
        authorization: Bearer token header.

    Returns:
        Dict with deletion count.
    """
    try:
        user_id = get_current_user_id(authorization)

        history_service = get_history_service()
        deleted_count = history_service.delete_user_history(user_id)

        return {
            "message": "History cleared successfully",
            "deleted_count": deleted_count,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.delete("/{record_id}", response_model=dict)
async def delete_record(record_id: str, authorization: str = Header(...)) -> dict:
    """Delete a specific screening record.

    Args:
        record_id: ID of record to delete.
        authorization: Bearer token header.

    Returns:
        Dict with success message.
    """
    try:
        user_id = get_current_user_id(authorization)

        history_service = get_history_service()
        deleted = history_service.delete_record(record_id, user_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Record not found",
            )

        return {"message": "Record deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )

