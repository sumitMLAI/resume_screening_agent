"""
MongoDB Conversation History Module
Stores and retrieves conversation history with last 10 messages limit
"""

import sys
import os

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import json

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from bson import ObjectId


@dataclass
class ConversationMessage:
    """Represents a single message in the conversation"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ConversationSession:
    """Represents a conversation session"""
    session_id: str
    messages: List[ConversationMessage] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    max_history: int = 10
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message and maintain max history size"""
        self.messages.append(ConversationMessage(role=role, content=content))
        # Keep only last N messages
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
        self.updated_at = datetime.now().isoformat()
    
    def get_last_n_messages(self, n: int = None) -> List[Dict[str, str]]:
        """Get last N messages as list of dicts"""
        n = n or self.max_history
        messages = self.messages[-n:]
        return [{"role": m.role, "content": m.content} for m in messages]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary"""
        return {
            "session_id": self.session_id,
            "messages": [
                {"role": m.role, "content": m.content, "timestamp": m.timestamp}
                for m in self.messages
            ],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "max_history": self.max_history,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConversationSession":
        """Create session from dictionary"""
        session = cls(
            session_id=data["session_id"],
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat()),
            max_history=data.get("max_history", 10),
        )
        for msg in data.get("messages", []):
            session.messages.append(ConversationMessage(
                role=msg["role"],
                content=msg["content"],
                timestamp=msg.get("timestamp", datetime.now().isoformat()),
            ))
        return session


class MongoDBHistoryManager:
    """
    Manages conversation history using MongoDB.
    
    Features:
    - Store conversation sessions
    - Maintain last 10 messages per session
    - Session-based history tracking
    """
    
    def __init__(
        self,
        connection_string: str = None,
        database_name: str = None,
        collection_name: str = None,
    ):
        """
        Initialize the MongoDB history manager
        
        Args:
            connection_string: MongoDB connection string (defaults to MONGO_URI env var)
            database_name: MongoDB database name (defaults to MONGO_DB env var)
            collection_name: MongoDB collection name (defaults to MONGO_COLLECTION env var)
        """
        self.connection_string = connection_string or os.getenv("MONGO_URI") or os.getenv("MONGODB_URI")
        self.database_name = database_name or os.getenv("MONGO_DB") or "hr_agent"
        self.collection_name = collection_name or os.getenv("MONGO_COLLECTION") or "conversation_history"
        self._client = None
        self._db = None
        self._collection = None
    
    def _connect(self) -> None:
        """Establish MongoDB connection"""
        if self._client is None:
            if not self.connection_string:
                raise RuntimeError("MongoDB connection string not configured")
            
            self._client = MongoClient(
                self.connection_string,
                serverSelectionTimeoutMS=5000,
            )
            # Test connection
            self._client.admin.command("ping")
            
            self._db = self._client[self.database_name]
            self._collection = self._db[self.collection_name]
    
    def _ensure_connected(self) -> None:
        """Ensure connection is established"""
        if self._client is None:
            self._connect()
    
    def create_session(self, session_id: str, max_history: int = 10) -> ConversationSession:
        """Create a new conversation session"""
        self._ensure_connected()
        
        session = ConversationSession(
            session_id=session_id,
            max_history=max_history,
        )
        
        self._collection.insert_one(session.to_dict())
        return session
    
    def get_session(self, session_id: str) -> Optional[ConversationSession]:
        """Get a conversation session by ID"""
        self._ensure_connected()
        
        doc = self._collection.find_one({"session_id": session_id})
        if doc:
            return ConversationSession.from_dict(doc)
        return None
    
    def add_message(self, session_id: str, role: str, content: str) -> ConversationSession:
        """Add a message to a session, creating if needed"""
        self._ensure_connected()
        
        session = self.get_session(session_id)
        if session is None:
            session = self.create_session(session_id)
        
        session.add_message(role, content)
        
        # Update in database
        self._collection.update_one(
            {"session_id": session_id},
            {"$set": session.to_dict()},
            upsert=True,
        )
        
        return session
    
    def get_messages(self, session_id: str, n: int = None) -> List[Dict[str, str]]:
        """Get last N messages from a session"""
        session = self.get_session(session_id)
        if session:
            return session.get_last_n_messages(n)
        return []
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a conversation session"""
        self._ensure_connected()
        
        result = self._collection.delete_one({"session_id": session_id})
        return result.deleted_count > 0
    
    def close(self) -> None:
        """Close MongoDB connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            self._collection = None
    
    def is_connected(self) -> bool:
        """Check if MongoDB is connected"""
        try:
            if self._client:
                self._client.admin.command("ping")
                return True
        except ConnectionFailure:
            pass
        return False


class InMemoryHistoryManager:
    """
    In-memory conversation history manager for testing and development.
    
    Same interface as MongoDBHistoryManager but stores data in memory.
    """
    
    def __init__(self, max_history: int = 10):
        """
        Initialize the in-memory history manager
        
        Args:
            max_history: Maximum number of messages to store per session
        """
        self.max_history = max_history
        self._sessions: Dict[str, ConversationSession] = {}
    
    def create_session(self, session_id: str, max_history: int = None) -> ConversationSession:
        """Create a new conversation session"""
        max_history = max_history or self.max_history
        session = ConversationSession(
            session_id=session_id,
            max_history=max_history,
        )
        self._sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[ConversationSession]:
        """Get a conversation session by ID"""
        return self._sessions.get(session_id)
    
    def add_message(self, session_id: str, role: str, content: str) -> ConversationSession:
        """Add a message to a session, creating if needed"""
        session = self.get_session(session_id)
        if session is None:
            session = self.create_session(session_id)
        
        session.add_message(role, content)
        self._sessions[session_id] = session
        return session
    
    def get_messages(self, session_id: str, n: int = None) -> List[Dict[str, str]]:
        """Get last N messages from a session"""
        session = self.get_session(session_id)
        if session:
            return session.get_last_n_messages(n)
        return []
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a conversation session"""
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False
    
    def list_sessions(self) -> List[str]:
        """List all session IDs"""
        return list(self._sessions.keys())
    
    def clear_all(self) -> None:
        """Clear all sessions"""
        self._sessions.clear()


# Factory function for history manager
def get_history_manager(use_mongodb: bool = None) -> Any:
    """
    Get the appropriate history manager
    
    Args:
        use_mongodb: If True, use MongoDB; if False, use in-memory; if None, auto-detect
        
    Returns:
        History manager instance
    """
    if use_mongodb is None:
        # Auto-detect: use MongoDB if connection string is available
        mongo_uri = os.getenv("MONGO_URI") or os.getenv("MONGODB_URI")
        use_mongodb = bool(mongo_uri)
    
    if use_mongodb:
        return MongoDBHistoryManager()
    else:
        return InMemoryHistoryManager()


# Singleton instances
_history_manager = None


def get_conversation_history() -> Any:
    """Get the conversation history manager singleton"""
    global _history_manager
    if _history_manager is None:
        _history_manager = get_history_manager()
    return _history_manager


def reset_conversation_history() -> None:
    """Reset the conversation history manager"""
    global _history_manager
    if _history_manager:
        if hasattr(_history_manager, 'close'):
            _history_manager.close()
    _history_manager = None

