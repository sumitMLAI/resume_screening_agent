"""
Skill Matching Agent for HR Resume Screening.

Extracts and matches skills between resume and job description.
"""

from typing import Any, Dict, Optional

from app.agents.base import BaseAgent
from app.config.templates import SKILL_MATCHING_PROMPT
from app.llm.grok_client import GroqClient, get_groq_client
from app.memory.shared_state import SharedState
from app.schemas.hr_request import SkillMatchingResult


class SkillMatchingAgent(BaseAgent):
    """Agent responsible for skill matching between resume and job description.

    Responsibilities:
        - Extract skills from resume
        - Match skills against job requirements
        - Identify missing critical skills
        - Calculate skill match score (0.0 - 1.0)
    """

    def __init__(self, groq_client: Optional[GroqClient] = None) -> None:
        """Initialize the Skill Matching Agent.

        Args:
            groq_client: Groq client for LLM calls (defaults to singleton).
        """
        super().__init__(groq_client=groq_client, name="SkillMatchingAgent")
        self.prompt_template = SKILL_MATCHING_PROMPT

    def analyze(self, state: SharedState) -> SkillMatchingResult:
        """Analyze skills in the resume against job description.

        Args:
            state: Shared state containing job description and resume.

        Returns:
            SkillMatchingResult with matched/missing skills and score.
        """
        # Build prompt with state data
        prompt = self.format_prompt(state)

        # Call LLM
        response = self.groq_client.call_llm(prompt)

        # Parse JSON response
        try:
            result_dict = self._parse_json_response(response)
        except Exception:
            return SkillMatchingResult(
                matched_skills=[],
                missing_skills=[],
                skill_match_score=0.0,
            )

        return SkillMatchingResult(
            matched_skills=result_dict.get("matched_skills", []),
            missing_skills=result_dict.get("missing_skills", []),
            skill_match_score=float(
                result_dict.get("skill_match_score", 0.0)
            ),
        )


def run_skill_matching(
    state: SharedState,
    groq_client: Optional[GroqClient] = None,
) -> Dict[str, Any]:
    """Convenience function to run skill matching analysis.

    Args:
        state: Shared state containing job description and resume.
        groq_client: Optional Groq client.

    Returns:
        Dictionary with skill matching results.
    """
    agent = SkillMatchingAgent(groq_client)
    return agent.run(state)


__all__ = ["SkillMatchingAgent", "run_skill_matching"]

