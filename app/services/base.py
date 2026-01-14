"""
Abstract Base Service for HR Resume Screening System.

This module defines the BaseService abstract class that all services
should inherit from, ensuring consistent interface and behavior.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseService(ABC):
    """Abstract base class for all services in the system."""

    def __init__(self, name: Optional[str] = None) -> None:
        """Initialize the base service.

        Args:
            name: Optional service name for logging.
        """
        self.name = name or self.__class__.__name__

    @abstractmethod
    def get_db(self) -> Any:
        """Get database connection or collection.

        Returns:
            Database connection or collection.
        """
        pass

    def to_dict(self, obj: Any) -> Dict[str, Any]:
        """Convert object to dictionary.

        Args:
            obj: Object to convert.

        Returns:
            Dictionary representation.
        """
        if hasattr(obj, "model_dump"):
            return obj.model_dump()
        if isinstance(obj, dict):
            return obj
        return {"result": obj}


__all__ = ["BaseService"]

