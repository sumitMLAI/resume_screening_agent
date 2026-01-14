"""
Authentication Service.

Business logic for authentication operations.
"""

from datetime import datetime, timezone
from typing import Any, Optional

from jose import JWTError

from app.database.db import get_db, PASSWORD_RESET_COLLECTION, USERS_COLLECTION
from app.schemas.user import (
    ForgotPassword,
    ResetPassword,
    TokenResponse,
    UserInDB,
    UserLogin,
    UserRegister,
)
from app.services.base import BaseService
from app.services.user_service import get_user_service
from app.utils.auth import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    generate_user_id,
    verify_password_reset_token,
)


class AuthService(BaseService):
    """Service class for authentication operations."""

    def __init__(self) -> None:
        """Initialize auth service."""
        super().__init__(name="AuthService")
        self.db = get_db()
        self.user_service = get_user_service()

    def get_db(self) -> Any:
        """Get database instance.

        Returns:
            Database instance.
        """
        return self.db

    def register(self, user_data: UserRegister) -> TokenResponse:
        """Register a new user and return tokens.

        Args:
            user_data: User registration data.

        Returns:
            TokenResponse with access and refresh tokens.

        Raises:
            ValueError: If email already registered.
        """
        # Check if email exists
        if self.user_service.email_exists(user_data.email):
            raise ValueError("Email already registered")

        # Register user
        user = self.user_service.register(user_data)

        # Create tokens
        return self._create_token_response(user)

    def login(self, login_data: UserLogin) -> TokenResponse:
        """Authenticate user and return tokens.

        Args:
            login_data: User login credentials.

        Returns:
            TokenResponse with access and refresh tokens.

        Raises:
            ValueError: If authentication fails.
        """
        # Authenticate user
        user = self.user_service.authenticate(
            email=login_data.email,
            password=login_data.password,
        )

        if user is None:
            raise ValueError("Invalid email or password")

        # Create tokens
        return self._create_token_response(user)

    def refresh_token(self, refresh_token: str) -> TokenResponse:
        """Refresh access token using refresh token.

        Args:
            refresh_token: Refresh token string.

        Returns:
            New TokenResponse with fresh tokens.

        Raises:
            ValueError: If refresh token is invalid.
        """
        try:
            payload = decode_token(refresh_token)

            if payload.get("type") != "refresh":
                raise ValueError("Invalid token type")

            user_id = payload.get("sub")
            if not user_id:
                raise ValueError("Invalid token payload")

            # Get user
            user = self.user_service.get_by_id(user_id)
            if user is None:
                raise ValueError("User not found")

            if not user.is_active:
                raise ValueError("User account is deactivated")

            # Create new tokens
            return self._create_token_response(user)

        except JWTError as e:
            raise ValueError(f"Invalid refresh token: {str(e)}")

    def forgot_password(self, request: ForgotPassword) -> dict:
        """Initiate password reset process.

        Args:
            request: Forgot password request with email.

        Returns:
            Dict with success message.
        """
        # Get user by email
        user = self.user_service.get_by_email(request.email)
        if user is None:
            return {
                "message": "If the email exists, a reset link has been sent"
            }

        # Create reset token
        reset_token, expires_at = create_password_reset_token(user.id)

        # Store reset token in database
        collection = self.db.get_collection(PASSWORD_RESET_COLLECTION)

        reset_doc = {
            "_id": f"pr_{generate_user_id()[:8]}",
            "user_id": user.id,
            "token": reset_token,
            "expires_at": expires_at,
            "used": False,
            "created_at": datetime.now(timezone.utc),
        }

        collection.insert_one(reset_doc)

        return {
            "message": "If the email exists, a reset link has been sent",
            "reset_token": reset_token,
            "expires_at": expires_at.isoformat(),
        }

    def reset_password(self, request: ResetPassword) -> dict:
        """Reset user password using reset token.

        Args:
            request: Reset password request with token and new password.

        Returns:
            Dict with success message.

        Raises:
            ValueError: If token is invalid or expired.
        """
        # Verify token and get user ID
        user_id = verify_password_reset_token(request.token)
        if user_id is None:
            raise ValueError("Invalid or expired reset token")

        # Check if token exists and not used
        collection = self.db.get_collection(PASSWORD_RESET_COLLECTION)

        reset_doc = collection.find_one({
            "token": request.token,
            "used": False,
            "expires_at": {"$gt": datetime.now(timezone.utc)},
        })

        if reset_doc is None:
            raise ValueError("Invalid or expired reset token")

        # Update password
        from app.utils.auth import hash_password
        hashed_pw = hash_password(request.new_password)

        # Update user password
        self.user_service.update_password(user_id, hashed_pw)

        # Mark token as used
        collection.update_one(
            {"_id": reset_doc["_id"]},
            {"$set": {"used": True}},
        )

        return {"message": "Password reset successful"}

    def verify_token(self, token: str) -> Optional[UserInDB]:
        """Verify an access token and return user.

        Args:
            token: Access token.

        Returns:
            User if token valid, None otherwise.
        """
        try:
            payload = decode_token(token)

            if payload.get("type") != "access":
                return None

            user_id = payload.get("sub")
            if not user_id:
                return None

            user = self.user_service.get_by_id(user_id)
            return user

        except JWTError:
            return None

    def _create_token_response(self, user: UserInDB) -> TokenResponse:
        """Create token response for a user.

        Args:
            user: User object.

        Returns:
            TokenResponse with tokens and user data.
        """
        # Create token data
        token_data = {
            "sub": user.id,
            "email": user.email,
            "role": (
                user.role.value
                if hasattr(user.role, "value")
                else user.role
            ),
        }

        # Create tokens
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        # Get expiration time
        from app.utils.auth import (
            ACCESS_TOKEN_EXPIRE_MINUTES,
            get_token_expiration,
        )
        expires_in = ACCESS_TOKEN_EXPIRE_MINUTES * 60

        # Create user response
        user_response = {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": (
                user.role.value
                if hasattr(user.role, "value")
                else user.role
            ),
            "is_active": user.is_active,
            "created_at": (
                user.created_at.isoformat()
                if hasattr(user.created_at, "isoformat")
                else user.created_at
            ),
            "last_login": (
                user.last_login.isoformat()
                if user.last_login and hasattr(user.last_login, "isoformat")
                else user.last_login
            ),
        }

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=expires_in,
            user=user_response,
        )


# Singleton instance
_auth_service: Optional[AuthService] = None


def get_auth_service() -> AuthService:
    """Get auth service singleton."""
    global _auth_service
    if _auth_service is None:
        _auth_service = AuthService()
    return _auth_service


def reset_auth_service() -> None:
    """Reset auth service singleton."""
    global _auth_service
    _auth_service = None


__all__ = ["AuthService", "get_auth_service", "reset_auth_service"]

