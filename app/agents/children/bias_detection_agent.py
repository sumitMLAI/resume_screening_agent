"""
Bias Detection Agent for HR Resume Screening.

Ensures fairness by detecting potential bias indicators.
"""

from typing import Any, Dict

from app.agents.base import BaseAgent
from app.config.templates import BIAS_DETECTION_PROMPT
from app.llm.grok_client import GroqClient, get_groq_client
from app.memory.shared_state import SharedState
from app.schemas.hr_request import BiasDetectionResult


class BiasDetectionAgent(BaseAgent):
    """Agent responsible for detecting potential bias in resumes.

    Responsibilities:
        - Detect name-based bias indicators (gender, ethnicity clues)
        - Identify college/university bias
        - Check for location-based bias
        - Detect age-related indicators
        - Ensure fair assessment
    """

    def __init__(self, groq_client: GroqClient = None) -> None:
        """Initialize the Bias Detection Agent.

        Args:
            groq_client: Groq client for LLM calls (defaults to singleton).
        """
        super().__init__(
            groq_client=groq_client, name="BiasDetectionAgent"
        )
        self.prompt_template = BIAS_DETECTION_PROMPT

    def analyze(self, state: SharedState) -> BiasDetectionResult:
        """Analyze resume for potential bias indicators.

        Args:
            state: Shared state containing resume text.

        Returns:
            BiasDetectionResult with bias detection status and notes.
        """
        prompt = self.prompt_template.format(resume=state.resume_text)

        response = self.groq_client.call_llm(prompt)

        try:
            result_dict = self._parse_json_response(response)
        except Exception:
            return BiasDetectionResult(
                bias_detected=False,
                bias_notes="",
            )

        return BiasDetectionResult(
            bias_detected=result_dict.get("bias_detected", False),
            bias_notes=result_dict.get("bias_notes", ""),
        )


def run_bias_detection(
    state: SharedState,
    groq_client: GroqClient = None,
) -> Dict[str, Any]:
    """Convenience function to run bias detection analysis.

    Args:
        state: Shared state containing resume text.
        groq_client: Optional Groq client.

    Returns:
        Dictionary with bias detection results.
    """
    agent = BiasDetectionAgent(groq_client)
    return agent.run(state)


__all__ = ["BiasDetectionAgent", "run_bias_detection"]

