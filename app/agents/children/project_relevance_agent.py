"""
Project Relevance Agent for HR Resume Screening.

Analyzes real-world projects and validates indirect skill coverage.
"""

from typing import Any, Dict, Optional

from app.agents.base import BaseAgent
from app.config.templates import PROJECT_RELEVANCE_PROMPT
from app.llm.grok_client import GroqClient, get_groq_client
from app.memory.shared_state import SharedState
from app.schemas.hr_request import ProjectRelevanceResult, RelevantProject


class ProjectRelevanceAgent(BaseAgent):
    """Agent responsible for analyzing project relevance.

    Responsibilities:
        - Identify relevant projects from resume
        - Evaluate project impact level
        - Assess whether missing skills are covered by project experience
        - Calculate project score (0.0 - 1.0)
    """

    def __init__(self, groq_client: Optional[GroqClient] = None) -> None:
        """Initialize the Project Relevance Agent.

        Args:
            groq_client: Groq client for LLM calls (defaults to singleton).
        """
        super().__init__(
            groq_client=groq_client, name="ProjectRelevanceAgent"
        )
        self.prompt_template = PROJECT_RELEVANCE_PROMPT

    def analyze(
        self,
        state: SharedState,
        skill_results: Optional[Dict[str, Any]] = None,
    ) -> ProjectRelevanceResult:
        """Analyze project relevance against job requirements.

        Args:
            state: Shared state containing job description and resume.
            skill_results: Optional skill matching results to consider.

        Returns:
            ProjectRelevanceResult with relevant projects, score, impact.
        """
        skill_dict = skill_results or state.get_skill_results_dict() or {}
        prompt = self.format_prompt(state, skill_results=skill_dict)

        response = self.groq_client.call_llm(prompt)

        try:
            result_dict = self._parse_json_response(response)
        except Exception:
            skill_score = float(
                skill_dict.get("skill_match_score", 0.5)
            ) if skill_dict else 0.5

            fallback_project_score = max(0.4, skill_score * 0.7)
            fallback_impact_level = (
                "Medium" if skill_score >= 0.6 else "Low"
            )

            return ProjectRelevanceResult(
                relevant_projects=[],
                project_score=fallback_project_score,
                impact_level=fallback_impact_level,
            )

        relevant_projects = []
        for project in result_dict.get("relevant_projects", []):
            relevant_projects.append(
                RelevantProject(
                    name=project.get("name", ""),
                    description=project.get("description", ""),
                    skills_demonstrated=project.get(
                        "skills_demonstrated", []
                    ),
                )
            )

        project_score = float(result_dict.get("project_score", 0.0))

        if len(relevant_projects) > 0 and project_score < 0.3:
            project_score = 0.3

        return ProjectRelevanceResult(
            relevant_projects=relevant_projects,
            project_score=project_score,
            impact_level=result_dict.get("impact_level", "Low"),
        )


def run_project_relevance(
    state: SharedState,
    groq_client: Optional[GroqClient] = None,
) -> Dict[str, Any]:
    """Convenience function to run project relevance analysis.

    Args:
        state: Shared state containing job description and resume.
        groq_client: Optional Groq client.

    Returns:
        Dictionary with project relevance results.
    """
    agent = ProjectRelevanceAgent(groq_client)
    return agent.run(state)


__all__ = ["ProjectRelevanceAgent", "run_project_relevance"]

