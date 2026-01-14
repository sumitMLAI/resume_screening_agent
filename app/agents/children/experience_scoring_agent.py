"""
Experience Scoring Agent for HR Resume Screening.

Evaluates candidate's experience: years, depth, and domain relevance.
"""

from typing import Any, Dict, Optional

from app.agents.base import BaseAgent
from app.config.templates import EXPERIENCE_SCORING_PROMPT
from app.llm.grok_client import GroqClient, get_groq_client
from app.memory.shared_state import SharedState
from app.schemas.hr_request import ExperienceScoringResult


class ExperienceScoringAgent(BaseAgent):
    """Agent responsible for evaluating candidate experience.

    Responsibilities:
        - Estimate years of experience from resume
        - Assess depth of responsibility (leadership, decision-making)
        - Evaluate domain relevance (industry alignment)
        - Calculate experience score (0.0 - 1.0)
    """

    def __init__(self, groq_client: Optional[GroqClient] = None) -> None:
        """Initialize the Experience Scoring Agent.

        Args:
            groq_client: Groq client for LLM calls (defaults to singleton).
        """
        super().__init__(
            groq_client=groq_client, name="ExperienceScoringAgent"
        )
        self.prompt_template = EXPERIENCE_SCORING_PROMPT

    def analyze(self, state: SharedState) -> ExperienceScoringResult:
        """Analyze candidate experience against job requirements.

        Args:
            state: Shared state containing job description and resume.

        Returns:
            ExperienceScoringResult with years, domain relevance, and score.
        """
        prompt = self.format_prompt(state)

        response = self.groq_client.call_llm(prompt)

        try:
            result_dict = self._parse_json_response(response)
        except Exception:
            return ExperienceScoringResult(
                years_of_experience=0.0,
                domain_relevance="Low",
                experience_score=0.0,
            )

        return ExperienceScoringResult(
            years_of_experience=float(
                result_dict.get("years_of_experience", 0.0)
            ),
            domain_relevance=result_dict.get("domain_relevance", "Low"),
            experience_score=float(
                result_dict.get("experience_score", 0.0)
            ),
        )


def run_experience_scoring(
    state: SharedState,
    groq_client: Optional[GroqClient] = None,
) -> Dict[str, Any]:
    """Convenience function to run experience scoring analysis.

    Args:
        state: Shared state containing job description and resume.
        groq_client: Optional Groq client.

    Returns:
        Dictionary with experience scoring results.
    """
    agent = ExperienceScoringAgent(groq_client)
    return agent.run(state)


__all__ = ["ExperienceScoringAgent", "run_experience_scoring"]

