"""
Groq API Client for LLM calls.

Provides mockable LLM interface for the multi-agent system.
"""

import logging
import os
from typing import Any, Dict, List, Optional

import requests
from unittest.mock import Mock, patch

from app.config.templates import SYSTEM_DEFAULTS


logger = logging.getLogger(__name__)


class GroqClient:
    """Client for interacting with Groq API (Llama models)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        mock_mode: bool = False,
    ) -> None:
        """Initialize the Groq client.

        Args:
            api_key: Groq API key (defaults to GROQ_API_KEY env var).
            mock_mode: If True, returns mock responses for testing.
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.mock_mode = mock_mode
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"

        if not self.api_key and not mock_mode:
            raise RuntimeError("GROQ_API_KEY environment variable not set")

    def _get_headers(self) -> Dict[str, str]:
        """Get API request headers.

        Returns:
            Headers dictionary.
        """
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

    def _get_payload(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Build API request payload.

        Args:
            messages: List of message dictionaries.
            temperature: Optional temperature setting.

        Returns:
            Payload dictionary.
        """
        return {
            "model": SYSTEM_DEFAULTS["model"],
            "messages": messages,
            "temperature": temperature or SYSTEM_DEFAULTS["temperature"],
            "max_tokens": SYSTEM_DEFAULTS["max_tokens"],
        }

    def call_llm(
        self,
        prompt: str,
        temperature: Optional[float] = None,
    ) -> str:
        """Call Groq API with a single prompt.

        Args:
            prompt: The prompt to send.
            temperature: Temperature setting (optional).

        Returns:
            LLM response text.
        """
        logger.info("[GROQ CLIENT] Calling Groq API...")
        logger.debug(
            "[GROQ CLIENT] Prompt length: %d chars", len(prompt)
        )
        logger.debug("[GROQ CLIENT] Model: %s", SYSTEM_DEFAULTS["model"])

        if self.mock_mode:
            logger.info("[GROQ CLIENT] Running in MOCK mode")
            return self._get_mock_response(prompt)

        messages = [{"role": "user", "content": prompt}]
        payload = self._get_payload(messages, temperature)

        logger.info("[GROQ CLIENT] Sending request to Groq API...")
        response = requests.post(
            self.base_url,
            headers=self._get_headers(),
            json=payload,
            timeout=SYSTEM_DEFAULTS["timeout"],
        )
        response.raise_for_status()

        data = response.json()
        content = data["choices"][0]["message"]["content"]

        logger.info(
            "[GROQ CLIENT] Response received - %d chars", len(content)
        )
        logger.debug(
            "[GROQ CLIENT] Response preview: %s...", content[:100]
        )

        return content

    def call_llm_with_history(
        self,
        prompt: str,
        conversation_history: List[Dict[str, str]],
        temperature: Optional[float] = None,
    ) -> str:
        """Call Groq API with conversation history.

        Args:
            prompt: The new prompt to send.
            conversation_history: List of previous messages.
            temperature: Temperature setting (optional).

        Returns:
            LLM response text.
        """
        if self.mock_mode:
            return self._get_mock_response(prompt)

        messages = conversation_history + [{"role": "user", "content": prompt}]
        payload = self._get_payload(messages, temperature)

        response = requests.post(
            self.base_url,
            headers=self._get_headers(),
            json=payload,
            timeout=SYSTEM_DEFAULTS["timeout"],
        )
        response.raise_for_status()

        data = response.json()
        return data["choices"][0]["message"]["content"]

    def call_llm_with_system_prompt(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
    ) -> str:
        """Call Groq API with system and user prompts.

        Args:
            system_prompt: System instruction.
            user_prompt: User message.
            temperature: Temperature setting (optional).

        Returns:
            LLM response text.
        """
        if self.mock_mode:
            return self._get_mock_response(user_prompt)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        payload = self._get_payload(messages, temperature)

        response = requests.post(
            self.base_url,
            headers=self._get_headers(),
            json=payload,
            timeout=SYSTEM_DEFAULTS["timeout"],
        )
        response.raise_for_status()

        data = response.json()
        return data["choices"][0]["message"]["content"]

    def _get_mock_response(self, prompt: str) -> str:
        """Generate mock response for testing.

        Args:
            prompt: The prompt that was sent.

        Returns:
            Mock response JSON string.
        """
        import json

        if "Skill Matching" in prompt:
            return json.dumps({
                "matched_skills": ["Python", "FastAPI"],
                "missing_skills": ["Kubernetes", "AWS"],
                "skill_match_score": 0.6,
            })
        elif "Experience Scoring" in prompt:
            return json.dumps({
                "years_of_experience": 5.0,
                "domain_relevance": "High",
                "experience_score": 0.8,
            })
        elif "Project Relevance" in prompt:
            return json.dumps({
                "relevant_projects": [
                    {
                        "name": "E-commerce Platform",
                        "description": "Built scalable e-commerce solution",
                        "skills_demonstrated": [
                            "Python",
                            "FastAPI",
                            "PostgreSQL",
                        ],
                    }
                ],
                "project_score": 0.75,
                "impact_level": "Medium",
            })
        elif "Bias Detection" in prompt:
            return json.dumps({
                "bias_detected": False,
                "bias_notes": "",
            })
        elif "HR Manager" in prompt or "parent" in prompt.lower():
            return json.dumps({
                "final_score": 0.72,
                "shortlist": True,
                "decision": "Accept",
                "reasoning": [
                    "Good skill match (60%)",
                    "Strong experience (80%)",
                    "Relevant project experience",
                    "No bias detected",
                ],
            })
        else:
            return json.dumps({
                "result": "Mock response",
                "input_length": len(prompt),
            })

    def set_mock_mode(self, enabled: bool) -> None:
        """Enable or disable mock mode.

        Args:
            enabled: True to enable mock mode.
        """
        self.mock_mode = enabled

    def parse_json_response(self, response: str) -> Dict[str, Any]:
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


# Singleton instance for application-wide use
_groq_client: Optional[GroqClient] = None


def get_groq_client(mock_mode: bool = False) -> GroqClient:
    """Get or create the Groq client singleton.

    Args:
        mock_mode: Whether to use mock mode.

    Returns:
        GroqClient instance.
    """
    global _groq_client
    if _groq_client is None:
        _groq_client = GroqClient(mock_mode=mock_mode)
    elif mock_mode:
        _groq_client.set_mock_mode(True)
    return _groq_client


def reset_groq_client() -> None:
    """Reset the Groq client singleton."""
    global _groq_client
    _groq_client = None


__all__ = [
    "GroqClient",
    "get_groq_client",
    "reset_groq_client",
]

