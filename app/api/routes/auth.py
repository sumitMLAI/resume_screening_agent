"""
Authentication API Routes.

FastAPI endpoints for user authentication (register, login, forgot password).
"""

from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from jose import JWTError

from app.schemas.user import (
    ForgotPassword,
    MessageResponse,
    ResetPassword,
    TokenRefresh,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.auth_service import get_auth_service
from app.services.user_service import get_user_service
from app.utils.auth import decode_token


router = APIRouter(prefix="/api/auth", tags=["Authentication"])

__all__ = ["router"]


async def get_current_user_id(
    authorization: Optional[str] = Depends(lambda x: x),
) -> Optional[str]:
    """Dependency to get current user ID from JWT token.

    Args:
        authorization: JWT token (injected by FastAPI dependency).

    Returns:
        User ID or None.

    Raises:
        HTTPException: If token is invalid.
    """
    if authorization is None:
        return None

    try:
        payload = decode_token(authorization)
        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user_id

    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not validate credentials: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(user_data: UserRegister) -> TokenResponse:

    """Register a new user.

    Creates a new user account with the provided email and password.
    Returns JWT tokens for immediate authentication.

    Args:
        user_data: User registration data (email, password, full_name).

    Returns:
        TokenResponse with access and refresh tokens.

    Raises:
        HTTPException: If email is already registered.
    """
    
    try:
        auth_service = get_auth_service()
        return auth_service.register(user_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        print(f"Unexpected error in register: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin) -> TokenResponse:
    """Authenticate user and return JWT tokens.

    Args:
        credentials: User login credentials (email, password).

    Returns:
        TokenResponse with access and refresh tokens.

    Raises:
        HTTPException: If credentials are invalid.
    """
    try:
        auth_service = get_auth_service()
        return auth_service.login(credentials)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: TokenRefresh) -> TokenResponse:
    """Refresh access token using refresh token.

    Args:
        request: TokenRefresh with refresh_token.

    Returns:
        New TokenResponse with fresh tokens.

    Raises:
        HTTPException: If refresh token is invalid.
    """
    try:
        auth_service = get_auth_service()
        return auth_service.refresh_token(request.refresh_token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(request: ForgotPassword) -> MessageResponse:
    """Initiate password reset process.

    Sends a password reset link to the provided email.
    Note: In development mode, the reset token is included in the response.
    In production, this would send an actual email.

    Args:
        request: ForgotPassword with email.

    Returns:
        MessageResponse indicating if email was sent.

    Raises:
        HTTPException: If email processing fails.
    """
    try:
        auth_service = get_auth_service()
        result = auth_service.forgot_password(request)
        return MessageResponse(message=result["message"])
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(request: ResetPassword) -> MessageResponse:
    """Reset user password using reset token.

    Args:
        request: ResetPassword with token and new_password.

    Returns:
        MessageResponse indicating success.

    Raises:
        HTTPException: If token is invalid or expired.
    """
    try:
        auth_service = get_auth_service()
        auth_service.reset_password(request)
        return MessageResponse(message="Password reset successful")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    authorization: Optional[str] = Header(None, alias="Authorization"),
) -> UserResponse:
    """Get current authenticated user's profile.

    Args:
        authorization: Bearer token header.

    Returns:
        UserResponse with user profile.

    Raises:
        HTTPException: If token is invalid or user not found.
    """
    try:
        # Extract token from Authorization header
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

        user_service = get_user_service()
        return user_service.get_user_response(user)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )

