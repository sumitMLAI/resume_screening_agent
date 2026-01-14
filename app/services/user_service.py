"""
User Service.

Business logic for user CRUD operations.
"""

from datetime import datetime, timezone
from typing import Any, Optional

from app.database.db import get_db, USERS_COLLECTION
from app.schemas.user import UserInDB, UserRegister, UserResponse
from app.services.base import BaseService
from app.utils.auth import generate_user_id, hash_password, verify_password


class UserService(BaseService):
    """Service class for user-related operations."""

    def __init__(self) -> None:
        """Initialize user service."""
        super().__init__(name="UserService")
        self.db = get_db()

    def get_db(self) -> Any:
        """Get database instance.

        Returns:
            Database instance.
        """
        return self.db

    def _get_collection(self) -> Any:
        """Get users collection.

        Returns:
            Users collection.
        """
        return self.db.get_collection(USERS_COLLECTION)

    def register(self, user_data: UserRegister) -> UserInDB:
        """Register a new user.

        Args:
            user_data: User registration data.

        Returns:
            Created user object.

        Raises:
            ValueError: If email already exists.
        """
        collection = self._get_collection()

        # Check if user already exists
        existing_user = collection.find_one({"email": user_data.email.lower()})
        if existing_user:
            raise ValueError("Email already registered")

        # Create user ID and hash password
        user_id = generate_user_id()
        hashed_pw = hash_password(user_data.password)

        # Create user document
        user_doc = {
            "_id": user_id,
            "email": user_data.email.lower(),
            "hashed_password": hashed_pw,
            "full_name": user_data.full_name,
            "role": "user",
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
            "last_login": None,
        }

        # Insert into database
        collection.insert_one(user_doc)

        return UserInDB(
            id=user_doc["_id"],
            email=user_doc["email"],
            hashed_password=user_doc["hashed_password"],
            full_name=user_doc["full_name"],
            role=user_doc["role"],
            is_active=user_doc["is_active"],
            created_at=user_doc["created_at"],
            last_login=user_doc["last_login"],
        )

    def authenticate(
        self,
        email: str,
        password: str,
    ) -> Optional[UserInDB]:
        """Authenticate a user with email and password.

        Args:
            email: User email.
            password: Plain text password.

        Returns:
            User object if authentication successful, None otherwise.
        """
        collection = self._get_collection()

        # Find user by email
        user_doc = collection.find_one({"email": email.lower()})
        if not user_doc:
            return None

        # Check if user is active
        if not user_doc.get("is_active", True):
            return None

        # Verify password
        if not verify_password(password, user_doc["hashed_password"]):
            return None

        # Update last login
        collection.update_one(
            {"_id": user_doc["_id"]},
            {"$set": {"last_login": datetime.now(timezone.utc)}},
        )

        return UserInDB(
            id=user_doc["_id"],
            email=user_doc["email"],
            hashed_password=user_doc["hashed_password"],
            full_name=user_doc["full_name"],
            role=user_doc["role"],
            is_active=user_doc["is_active"],
            created_at=user_doc["created_at"],
            last_login=datetime.now(timezone.utc),
        )

    def get_by_id(self, user_id: str) -> Optional[UserInDB]:
        """Get user by ID.

        Args:
            user_id: User ID.

        Returns:
            User object if found, None otherwise.
        """
        collection = self._get_collection()

        user_doc = collection.find_one({"_id": user_id})
        if not user_doc:
            return None

        return UserInDB(
            id=user_doc["_id"],
            email=user_doc["email"],
            hashed_password=user_doc["hashed_password"],
            full_name=user_doc["full_name"],
            role=user_doc["role"],
            is_active=user_doc["is_active"],
            created_at=user_doc["created_at"],
            last_login=user_doc.get("last_login"),
        )

    def get_by_email(self, email: str) -> Optional[UserInDB]:
        """Get user by email.

        Args:
            email: User email.

        Returns:
            User object if found, None otherwise.
        """
        collection = self._get_collection()

        user_doc = collection.find_one({"email": email.lower()})
        if not user_doc:
            return None

        return UserInDB(
            id=user_doc["_id"],
            email=user_doc["email"],
            hashed_password=user_doc["hashed_password"],
            full_name=user_doc["full_name"],
            role=user_doc["role"],
            is_active=user_doc["is_active"],
            created_at=user_doc["created_at"],
            last_login=user_doc.get("last_login"),
        )

    def update_password(self, user_id: str, new_password: str) -> bool:
        """Update user password.

        Args:
            user_id: User ID.
            new_password: New password (will be hashed).

        Returns:
            True if update successful.
        """
        collection = self._get_collection()

        hashed_pw = hash_password(new_password)

        result = collection.update_one(
            {"_id": user_id},
            {"$set": {"hashed_password": hashed_pw}},
        )

        return result.modified_count > 0

    def deactivate_user(self, user_id: str) -> bool:
        """Deactivate a user account.

        Args:
            user_id: User ID.

        Returns:
            True if deactivation successful.
        """
        collection = self._get_collection()

        result = collection.update_one(
            {"_id": user_id},
            {"$set": {"is_active": False}},
        )

        return result.modified_count > 0

    def delete_user(self, user_id: str) -> bool:
        """Delete a user account.

        Args:
            user_id: User ID.

        Returns:
            True if deletion successful.
        """
        collection = self._get_collection()

        result = collection.delete_one({"_id": user_id})

        return result.deleted_count > 0

    def get_user_response(self, user: UserInDB) -> UserResponse:
        """Convert UserInDB to UserResponse.

        Args:
            user: UserInDB object.

        Returns:
            UserResponse object.
        """
        return UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
            last_login=user.last_login,
        )

    def email_exists(self, email: str) -> bool:
        """Check if email is already registered.

        Args:
            email: Email to check.

        Returns:
            True if email exists.
        """
        collection = self._get_collection()

        return collection.count_documents({"email": email.lower()}) > 0


# Singleton instance
_user_service: Optional[UserService] = None


def get_user_service() -> UserService:
    """Get user service singleton."""
    global _user_service
    if _user_service is None:
        _user_service = UserService()
    return _user_service


def reset_user_service() -> None:
    """Reset user service singleton."""
    global _user_service
    _user_service = None


__all__ = ["UserService", "get_user_service", "reset_user_service"]

