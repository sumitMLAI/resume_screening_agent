"""
MongoDB Database Connection Module.

Manages MongoDB connections for the HR Agent application.
"""

from typing import Optional

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

from app.config.config import get_mongodb_config


# Collection names as constants
USERS_COLLECTION = "users"
HISTORY_COLLECTION = "screening_history"
PASSWORD_RESET_COLLECTION = "password_resets"


class DatabaseConnection:
    """MongoDB database connection manager.

    Provides singleton pattern for database connection management.
    """

    _instance: Optional["DatabaseConnection"] = None
    _client: Optional[MongoClient] = None

    def __new__(cls) -> "DatabaseConnection":
        """Singleton pattern implementation."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        """Initialize database connection parameters."""
        if not hasattr(self, "_initialized"):
            config = get_mongodb_config()
            self.connection_string = config.uri
            self.database_name = config.database_name
            self._initialized = True

    def _connect(self) -> MongoClient:
        """Establish MongoDB connection.

        Returns:
            MongoClient instance.

        Raises:
            RuntimeError: If MongoDB connection string is not configured.
        """
        if self._client is None:
            if not self.connection_string:
                raise RuntimeError(
                    "MongoDB connection string not configured. "
                    "Set MONGO_URI or MONGODB_URI env variable."
                )

            self._client = MongoClient(
                self.connection_string,
                serverSelectionTimeoutMS=5000,
            )
            # Test connection
            self._client.admin.command("ping")

        return self._client

    def get_client(self) -> MongoClient:
        """Get MongoDB client instance.

        Returns:
            MongoClient instance.
        """
        return self._connect()

    def get_database(self):
        """Get database instance.

        Returns:
            Database instance.
        """
        client = self._connect()
        return client[self.database_name]

    def get_collection(self, collection_name: str):
        """Get a collection by name.

        Args:
            collection_name: Name of the collection.

        Returns:
            Collection instance.
        """
        db = self.get_database()
        return db[collection_name]

    def close(self) -> None:
        """Close the MongoDB connection."""
        if self._client:
            self._client.close()
            self._client = None

    def is_connected(self) -> bool:
        """Check if MongoDB is connected.

        Returns:
            True if connected, False otherwise.
        """
        try:
            if self._client:
                self._client.admin.command("ping")
                return True
        except ConnectionFailure:
            pass
        return False


def get_db() -> DatabaseConnection:
    """Get database connection singleton.

    Returns:
        DatabaseConnection instance.
    """
    return DatabaseConnection()


def init_db() -> DatabaseConnection:
    """Initialize database and create necessary indexes.

    Returns:
        DatabaseConnection instance.
    """
    db = get_db()

    # Check if MongoDB is configured before trying to initialize
    if not db.connection_string:
        print("MongoDB not configured, skipping database initialization")
        return db

    try:
        client = db.get_client()

        # Get database and collections
        database = client[db.database_name]
        users_collection = database[USERS_COLLECTION]
        history_collection = database[HISTORY_COLLECTION]

        # Create indexes for users collection
        users_collection.create_index("email", unique=True)
        users_collection.create_index("created_at")

        # Create indexes for history collection
        history_collection.create_index("user_id")
        history_collection.create_index("created_at")

        print(f"Database initialized. Connected to: {db.database_name}")
    except Exception as e:
        print(f"Warning: Could not initialize database indexes: {e}")

    return db


def close_db() -> None:
    """Close database connection."""
    db = get_db()
    db.close()


__all__ = [
    "DatabaseConnection",
    "get_db",
    "init_db",
    "close_db",
    "USERS_COLLECTION",
    "HISTORY_COLLECTION",
    "PASSWORD_RESET_COLLECTION",
]

