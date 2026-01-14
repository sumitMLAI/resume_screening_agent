"""
Abstract Base Agent for HR Resume Screening System.

This module defines the BaseAgent abstract class that all agents
should inherit from, ensuring consistent interface and behavior.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from app.llm.grok_client import GroqClient, get_groq_client
from app.memory.shared_state import SharedState


class BaseAgent(ABC):
    """Abstract base class for all agents in the HR screening system."""

    def __init__(
        self,
        groq_client: Optional[GroqClient] = None,
        name: Optional[str] = None,
    ) -> None:
        """Initialize the base agent.

        Args:
            groq_client: Groq client for LLM calls (defaults to singleton).
            name: Optional agent name for logging.
        """
        self.groq_client = groq_client if groq_client is not None else get_groq_client()
        self.name = name or self.__class__.__name__
        self._prompt_template: Optional[str] = None

    @property
    def prompt_template(self) -> Optional[str]:
        """Get the prompt template for this agent."""
        return self._prompt_template

    @prompt_template.setter
    def prompt_template(self, template: str) -> None:
        """Set the prompt template for this agent.

        Args:
            template: The prompt template string.
        """
        self._prompt_template = template

    @abstractmethod
    def analyze(self, state: SharedState) -> Any:
        """Analyze the resume against job description.

        Args:
            state: Shared state containing job description and resume.

        Returns:
            Analysis result specific to the agent.
        """
        pass

    def run(self, state: SharedState) -> Dict[str, Any]:
        """Run the analysis and return dictionary result.

        Args:
            state: Shared state containing job description and resume.

        Returns:
            Dictionary with analysis results.
        """
        result = self.analyze(state)
        if hasattr(result, "model_dump"):
            return result.model_dump()
        if isinstance(result, dict):
            return result
        return {"result": result}

    def format_prompt(
        self,
        state: SharedState,
        **kwargs: Any,
    ) -> str:
        """Format the prompt template with state data.

        Args:
            state: Shared state containing job and resume info.
            **kwargs: Additional formatting arguments.

        Returns:
            Formatted prompt string.
        """
        if not self.prompt_template:
            raise ValueError(
                f"{self.name}: Prompt template not set"
            )

        context = {
            "job_description": state.job_description,
            "resume": state.resume_text,
            **kwargs,
        }

        return self.prompt_template.format(**context)

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON from LLM response.

        Args:
            response: Raw LLM response text.

        Returns:
            Parsed JSON dictionary.
        """
        import json

        response = response.strip()

        # Remove code block markers if present
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]

        response = response.strip()

        return json.loads(response)


__all__ = ["BaseAgent"]

