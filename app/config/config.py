"""
Configuration Management Module.

Centralized configuration management for the HR Agent application.
Handles environment variables, MongoDB settings, and other configuration.
"""

import os
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class MongoDBConfig:
    """MongoDB configuration settings."""

    uri: str = ""
    database_name: str = "hr_agent"
    collection_prefix: str = ""

    def __post_init__(self) -> None:
        """Initialize MongoDB config from environment variables."""
        self.uri = os.getenv("MONGO_URI") or os.getenv("MONGODB_URI", "")
        self.database_name = os.getenv("MONGO_DB", "hr_agent")

    @property
    def is_configured(self) -> bool:
        """Check if MongoDB is properly configured."""
        return bool(self.uri)


@dataclass
class GroqConfig:
    """Groq API configuration settings."""

    api_key: str = ""
    model: str = "llama-3.3-70b-versatile"
    temperature: float = 0.7
    max_tokens: int = 1024
    timeout: int = 60

    def __post_init__(self) -> None:
        """Initialize Groq config from environment variables."""
        self.api_key = os.getenv("GROQ_API_KEY", "")
        self.model = os.getenv("GROQ_MODEL", self.model)
        self.temperature = float(os.getenv("GROQ_TEMPERATURE", self.temperature))
        self.max_tokens = int(os.getenv("GROQ_MAX_TOKENS", self.max_tokens))
        self.timeout = int(os.getenv("GROQ_TIMEOUT", self.timeout))

    @property
    def is_configured(self) -> bool:
        """Check if Groq API is properly configured."""
        return bool(self.api_key)


@dataclass
class AppConfig:
    """Application configuration settings."""

    app_name: str = "HR Resume Screening System"
    app_version: str = "1.0.0"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000

    def __post_init__(self) -> None:
        """Initialize app config from environment variables."""
        self.app_name = os.getenv("APP_NAME", self.app_name)
        self.app_version = os.getenv("APP_VERSION", self.app_version)
        self.debug = os.getenv("DEBUG", "").lower() in ("true", "1", "yes")
        self.host = os.getenv("APP_HOST", self.host)
        self.port = int(os.getenv("APP_PORT", self.port))


class Config:
    """Centralized configuration manager.

    This class provides a single source of truth for all configuration
    settings, loading from environment variables and providing
    type-safe access to configuration values.
    """

    def __init__(self) -> None:
        """Initialize configuration manager."""
        self._loaded = False
        self._env_file_path: Optional[str] = None

        # Initialize sub-configs
        self.mongodb: MongoDBConfig = MongoDBConfig()
        self.groq: GroqConfig = GroqConfig()
        self.app: AppConfig = AppConfig()

    def load_env_file(
        self,
        env_file_path: Optional[str] = None,
        override: bool = True,
    ) -> None:
        """Load environment variables from .env file.

        Args:
            env_file_path: Path to .env file. If None, looks for .env
                          in current directory or parent directories.
            override: If True, existing env vars will be overwritten.
        """
        from dotenv import load_dotenv

        if env_file_path is None:
            # Look for .env file in common locations
            possible_paths = [
                ".env",
                os.path.join(os.path.dirname(__file__), "..", "..", ".env"),
                os.path.join(os.path.dirname(__file__), "..", ".env"),
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    env_file_path = path
                    break

        if env_file_path and os.path.exists(env_file_path):
            load_dotenv(env_file_path, override=override)
            self._env_file_path = env_file_path
            print(f"Loaded environment from: {env_file_path}")

        # Re-initialize sub-configs after loading env file
        self.mongodb = MongoDBConfig()
        self.groq = GroqConfig()
        self.app = AppConfig()
        self._loaded = True

    @property
    def is_mongodb_configured(self) -> bool:
        """Check if MongoDB is configured."""
        return self.mongodb.is_configured

    @property
    def is_groq_configured(self) -> bool:
        """Check if Groq API is configured."""
        return self.groq.is_configured

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by key.

        Args:
            key: Configuration key (e.g., 'MONGO_URI', 'GROQ_API_KEY').
            default: Default value if key not found.

        Returns:
            Configuration value or default.
        """
        return os.getenv(key, default)

    def to_dict(self) -> Dict[str, Any]:
        """Get configuration as dictionary (safe for logging).

        Returns:
            Dictionary with configuration values (excluding secrets).
        """
        return {
            "app": {
                "name": self.app.app_name,
                "version": self.app.app_version,
                "debug": self.app.debug,
                "host": self.app.host,
                "port": self.app.port,
            },
            "mongodb": {
                "uri_configured": self.mongodb.is_configured,
                "database_name": self.mongodb.database_name,
            },
            "groq": {
                "model": self.groq.model,
                "temperature": self.groq.temperature,
                "max_tokens": self.groq.max_tokens,
                "timeout": self.groq.timeout,
            },
        }


# Global configuration instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global configuration instance.

    Returns:
        Config instance.
    """
    global _config
    if _config is None:
        _config = Config()
    return _config


def reset_config() -> None:
    """Reset the global configuration instance."""
    global _config
    _config = None


# Convenience functions for accessing specific configs
def get_mongodb_config() -> MongoDBConfig:
    """Get MongoDB configuration.

    Returns:
        MongoDBConfig instance.
    """
    return get_config().mongodb


def get_groq_config() -> GroqConfig:
    """Get Groq API configuration.

    Returns:
        GroqConfig instance.
    """
    return get_config().groq


def get_app_config() -> AppConfig:
    """Get application configuration.

    Returns:
        AppConfig instance.
    """
    return get_config().app


__all__ = [
    "Config",
    "get_config",
    "reset_config",
    "MongoDBConfig",
    "GroqConfig",
    "AppConfig",
    "get_mongodb_config",
    "get_groq_config",
    "get_app_config",
]

