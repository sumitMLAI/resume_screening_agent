"""
Parent Agent (HR Manager) - Orchestrates child agents for HR Resume Screening.

Supports both original ThreadPool-based orchestration and LangGraph workflow.
"""

import logging
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional

from app.agents.base import BaseAgent
from app.agents.children.bias_detection_agent import BiasDetectionAgent
from app.agents.children.experience_scoring_agent import ExperienceScoringAgent
from app.agents.children.project_relevance_agent import ProjectRelevanceAgent
from app.agents.children.skill_matching_agent import SkillMatchingAgent
from app.config.templates import PARENT_AGENT_PROMPT
from app.llm.grok_client import GroqClient, get_groq_client
from app.memory.shared_state import SharedState, get_state_manager
from app.schemas.hr_request import (
    HRScreeningResponse,
    ShortlistDecision,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(
        0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )

# LangGraph imports (optional - for LangGraph-based workflow)
try:
    from app.agents.workflow import compile_workflow
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False


class ParentAgent(BaseAgent):
    """HR Manager Agent - Parent agent that orchestrates all child agents.

    Responsibilities:
        - Receive job description and resume
        - Orchestrate child agents in parallel
        - Validate fairness (bias check)
        - Aggregate results from all child agents
        - Calculate final score using weighted aggregation
        - Produce explainable hiring decision
    """

    def __init__(
        self,
        groq_client: Optional[GroqClient] = None,
        max_workers: int = 4,
    ) -> None:
        """Initialize the Parent Agent.

        Args:
            groq_client: Groq client for LLM calls (defaults to singleton).
            max_workers: Maximum parallel workers for child agents.
        """
        super().__init__(groq_client=groq_client, name="ParentAgent")
        self.prompt_template = PARENT_AGENT_PROMPT
        self.max_workers = max_workers
        self.state_manager = get_state_manager()

        # Initialize child agents
        self.skill_agent = SkillMatchingAgent(groq_client)
        self.experience_agent = ExperienceScoringAgent(groq_client)
        self.project_agent = ProjectRelevanceAgent(groq_client)
        self.bias_agent = BiasDetectionAgent(groq_client)

    def screen(
        self,
        job_description: str,
        resume_text: str,
    ) -> HRScreeningResponse:
        """Screen a resume against a job description.

        Args:
            job_description: The job requirements.
            resume_text: The candidate's resume.

        Returns:
            HRScreeningResponse with final decision.
        """
        logger.info("=" * 60)
        logger.info("[PARENT AGENT] Starting HR Resume Screening")
        logger.info("=" * 60)
        logger.info(
            "[PARENT AGENT] Job Description Length: %d chars",
            len(job_description)
        )
        logger.info(
            "[PARENT AGENT] Resume Text Length: %d chars",
            len(resume_text)
        )

        # Create shared state
        state = self.state_manager.create_state()
        state.set_job_info(job_description, resume_text)

        # Run all child agents in parallel
        self._run_child_agents_parallel(state)

        # Aggregate results and make final decision
        response = self._aggregate_results(state)

        logger.info("[PARENT AGENT] Final Decision: %s", response.decision)
        logger.info("[PARENT AGENT] Final Score: %s", response.final_score)
        logger.info("[PARENT AGENT] Shortlist: %s", response.shortlist)
        logger.info("[PARENT AGENT] HR Resume Screening Complete")
        logger.info("=" * 60)

        # Clean up state
        if state.request_id:
            self.state_manager.delete_state(state.request_id)

        return response

    def _run_child_agents_parallel(self, state: SharedState) -> None:
        """Run all child agents in parallel using thread pool.

        Args:
            state: Shared state with job and resume info.
        """
        logger.info("=" * 60)
        logger.info("[PARENT AGENT] Starting parallel execution of child agents")
        logger.info("=" * 60)

        def run_skill() -> tuple:
            logger.info("[AGENT CALL] Skill Matching Agent - Starting")
            result = self.skill_agent.analyze(state)
            state.set_skill_results(result)
            logger.info(
                "[AGENT COMPLETE] Skill Matching Agent - Score: %.2f",
                result.skill_match_score
            )
            return "skill", result

        def run_experience() -> tuple:
            logger.info("[AGENT CALL] Experience Scoring Agent - Starting")
            result = self.experience_agent.analyze(state)
            state.set_experience_results(result)
            logger.info(
                "[AGENT COMPLETE] Experience Scoring Agent - Score: %.2f",
                result.experience_score
            )
            return "experience", result

        def run_project() -> tuple:
            logger.info("[AGENT CALL] Project Relevance Agent - Starting")
            skill_results = state.get_skill_results_dict()
            result = self.project_agent.analyze(state, skill_results)
            state.set_project_results(result)
            logger.info(
                "[AGENT COMPLETE] Project Relevance Agent - Score: %.2f",
                result.project_score
            )
            return "project", result

        def run_bias() -> tuple:
            logger.info("[AGENT CALL] Bias Detection Agent - Starting")
            result = self.bias_agent.analyze(state)
            state.set_bias_results(result)
            logger.info(
                "[AGENT COMPLETE] Bias Detection Agent - Detected: %s",
                result.bias_detected
            )
            return "bias", result

        # Execute all agents in parallel
        logger.info("[PARENT AGENT] Launching 4 child agents in parallel...")
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [
                executor.submit(run_skill),
                executor.submit(run_experience),
                executor.submit(run_project),
                executor.submit(run_bias),
            ]

            # Wait for all to complete
            for future in as_completed(futures):
                try:
                    agent_name, result = future.result()
                    logger.info(
                        "[PARENT AGENT] %s Agent completed successfully",
                        agent_name.upper()
                    )
                except Exception as e:
                    logger.error("[PARENT AGENT] Agent error: %s", e)

        logger.info("[PARENT AGENT] All child agents completed")
        logger.info("=" * 60)

    def _aggregate_results(self, state: SharedState) -> HRScreeningResponse:
        """Aggregate results from all child agents and produce final decision.

        Args:
            state: Shared state with all child agent results.

        Returns:
            Final HR screening response.
        """
        # Get results from state
        skill_results = state.skill_results
        experience_results = state.experience_results
        project_results = state.project_results
        bias_results = state.bias_results

        # Default values if any agent failed
        skill_score = (
            skill_results.skill_match_score if skill_results else 0.0
        )
        exp_score = (
            experience_results.experience_score
            if experience_results else 0.0
        )
        proj_score = (
            project_results.project_score if project_results else 0.0
        )
        bias_detected = (
            bias_results.bias_detected if bias_results else False
        )

        # Calculate weighted final score
        # Weights: Skill 40%, Experience 30%, Project 30%
        final_score = (skill_score * 0.4) + (exp_score * 0.3) + (proj_score * 0.3)
        final_score = round(final_score, 2)

        # Determine shortlisting based on rules
        # Rule 1: Cannot shortlist if bias detected
        # Rule 2: Shortlist if final_score >= 0.6

        shortlist = not bias_detected and final_score >= 0.6

        # Determine decision
        if bias_detected:
            decision = ShortlistDecision.REJECT
            reasoning = ["Bias detected - cannot proceed with hiring"]
        elif final_score >= 0.7:
            decision = ShortlistDecision.ACCEPT
            reasoning = self._build_accept_reasoning(
                skill_results, experience_results, project_results
            )
        elif final_score >= 0.5:
            decision = ShortlistDecision.REVIEW
            reasoning = self._build_review_reasoning(
                skill_results, experience_results, project_results
            )
        else:
            decision = ShortlistDecision.REJECT
            reasoning = self._build_reject_reasoning(
                skill_results, experience_results, project_results
            )

        # Add bias note if applicable
        if bias_results and bias_results.bias_notes:
            reasoning.append(f"Bias Note: {bias_results.bias_notes}")

        return HRScreeningResponse(
            final_score=final_score,
            shortlist=shortlist,
            decision=decision,
            reasoning=reasoning,
            skill_match_score=skill_score * 100,
            experience_score=exp_score * 100,
            project_score=proj_score * 100,
            bias_detected=bias_detected,
            matched_skills=(
                skill_results.matched_skills if skill_results else []
            ),
            missing_skills=(
                skill_results.missing_skills if skill_results else []
            ),
        )

    def _build_accept_reasoning(
        self,
        skill: Any,
        exp: Any,
        project: Any,
    ) -> List[str]:
        """Build reasoning for acceptance."""
        reasoning = []

        if skill:
            reasoning.append(
                f"Strong skill match ({int(skill.skill_match_score * 100)}%)"
            )

        if exp:
            reasoning.append(
                f"Good experience level ({exp.years_of_experience:.1f} years)"
            )
            reasoning.append(f"Domain relevance: {exp.domain_relevance}")

        if project:
            reasoning.append(
                f"Relevant project experience with {project.impact_level} impact"
            )

        return reasoning

    def _build_review_reasoning(
        self,
        skill: Any,
        exp: Any,
        project: Any,
    ) -> List[str]:
        """Build reasoning for review needed."""
        reasoning = []

        if skill:
            reasoning.append(
                f"Partial skill match ({int(skill.skill_match_score * 100)}%)"
            )
            if skill.missing_skills:
                reasoning.append(
                    "Missing skills: "
                    f"{', '.join(skill.missing_skills[:3])}"
                )

        if exp:
            reasoning.append(
                f"Experience score: {int(exp.experience_score * 100)}%"
            )

        if project:
            reasoning.append(
                "Project experience may need further evaluation"
            )

        return reasoning

    def _build_reject_reasoning(
        self,
        skill: Any,
        exp: Any,
        project: Any,
    ) -> List[str]:
        """Build reasoning for rejection."""
        reasoning = []

        if skill:
            reasoning.append(
                f"Low skill match ({int(skill.skill_match_score * 100)}%)"
            )
            if skill.missing_skills:
                reasoning.append(
                    f"Critical missing skills: {', '.join(skill.missing_skills[:3])}"
                )

        if exp:
            reasoning.append(
                f"Insufficient experience ({exp.years_of_experience:.1f} years)"
            )

        if project:
            reasoning.append("Limited relevant project experience")

        return reasoning

    def analyze(self, state: SharedState) -> HRScreeningResponse:
        """Analyze resume using all child agents.

        Args:
            state: Shared state with job description and resume.

        Returns:
            HRScreeningResponse with final decision.
        """
        return self.screen(state.job_description, state.resume_text)


def run_hr_screening(
    job_description: str,
    resume_text: str,
    groq_client: Optional[GroqClient] = None,
) -> Dict[str, Any]:
    """Convenience function to run HR screening.

    Args:
        job_description: The job requirements.
        resume_text: The candidate's resume.
        groq_client: Optional Groq client.

    Returns:
        Dictionary with final screening results.
    """
    agent = ParentAgent(groq_client)
    response = agent.screen(job_description, resume_text)
    return response.model_dump()


# =====================
# LangGraph-based Methods
# =====================

class LangGraphParentAgent(BaseAgent):
    """HR Manager Agent using LangGraph for workflow orchestration.

    This class provides LangGraph-based multi-agent orchestration
    as an alternative to the ThreadPool-based ParentAgent.
    """

    def __init__(self, use_checkpointer: bool = False) -> None:
        """Initialize the LangGraph Parent Agent.

        Args:
            use_checkpointer: Whether to use MemorySaver for checkpoints.
        """
        super().__init__(name="LangGraphParentAgent")
        self.use_checkpointer = use_checkpointer
        self.workflow = None

    def _get_workflow(self) -> Any:
        """Get or create the compiled workflow."""
        if self.workflow is None:
            if self.use_checkpointer:
                from app.agents.workflow import (
                    create_workflow_with_checkpointer,
                )
                self.workflow = create_workflow_with_checkpointer()
            else:
                self.workflow = compile_workflow()
        return self.workflow

    def screen(
        self,
        job_description: str,
        resume_text: str,
    ) -> HRScreeningResponse:
        """Screen a resume using LangGraph workflow.

        Args:
            job_description: The job requirements.
            resume_text: The candidate's resume.

        Returns:
            HRScreeningResponse with final decision.
        """
        from app.agents.langgraph_state import create_initial_state
        from app.schemas.hr_request import ShortlistDecision

        # Create initial state
        initial_state = create_initial_state(job_description, resume_text)

        # Get workflow and run
        app = self._get_workflow()
        final_state = app.invoke(initial_state)

        # Convert to HRScreeningResponse
        return HRScreeningResponse(
            final_score=final_state.get("final_score", 0.0),
            shortlist=final_state.get("shortlist", False),
            decision=ShortlistDecision(
                final_state.get("decision", "Reject")
            ),
            reasoning=final_state.get("reasoning", []),
            skill_match_score=final_state.get("skill_match_score"),
            experience_score=final_state.get("experience_score"),
            project_score=final_state.get("project_score"),
            bias_detected=final_state.get("bias_detected"),
            matched_skills=final_state.get("matched_skills"),
            missing_skills=final_state.get("missing_skills"),
        )

    def analyze(self, state: SharedState) -> HRScreeningResponse:
        """Analyze resume using LangGraph workflow.

        Args:
            state: Shared state with job description and resume.

        Returns:
            HRScreeningResponse with final decision.
        """
        return self.screen(state.job_description, state.resume_text)


def run_hr_screening_langgraph(
    job_description: str,
    resume_text: str,
    use_checkpointer: bool = False,
) -> Dict[str, Any]:
    """Convenience function to run HR screening using LangGraph.

    Args:
        job_description: The job requirements.
        resume_text: The candidate's resume.
        use_checkpointer: Whether to use checkpointing.

    Returns:
        Dictionary with final screening results.
    """
    agent = LangGraphParentAgent(use_checkpointer=use_checkpointer)
    response = agent.screen(job_description, resume_text)
    return response.model_dump()


__all__ = [
    "ParentAgent",
    "LangGraphParentAgent",
    "run_hr_screening",
    "run_hr_screening_langgraph",
]

