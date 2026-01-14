"""Configuration Module.

Contains configuration management classes and utilities.
"""

from app.config.config import (
    Config,
    get_config,
    reset_config,
    MongoDBConfig,
    GroqConfig,
    AppConfig,
    get_mongodb_config,
    get_groq_config,
    get_app_config,
)
from app.config.templates import (
    SKILL_MATCHING_PROMPT,
    EXPERIENCE_SCORING_PROMPT,
    PROJECT_RELEVANCE_PROMPT,
    BIAS_DETECTION_PROMPT,
    PARENT_AGENT_PROMPT,
    DEFAULT_JOB_DESCRIPTION,
    SYSTEM_DEFAULTS,
)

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
    "SKILL_MATCHING_PROMPT",
    "EXPERIENCE_SCORING_PROMPT",
    "PROJECT_RELEVANCE_PROMPT",
    "BIAS_DETECTION_PROMPT",
    "PARENT_AGENT_PROMPT",
    "DEFAULT_JOB_DESCRIPTION",
    "SYSTEM_DEFAULTS",
]

