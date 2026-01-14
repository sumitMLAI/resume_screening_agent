"""
Shared State Management for Multi-Agent HR Resume Screening System.

Enables communication and state sharing between parent and child agents.
"""

import json
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from app.schemas.hr_request import (
    BiasDetectionResult,
    ExperienceScoringResult,
    ProjectRelevanceResult,
    SkillMatchingResult,
)


class SharedState:
    """Shared state for inter-agent communication in the multi-agent system.

    This class maintains the state that all agents can read and write to,
    enabling collaborative decision-making.
    """

    def __init__(
        self,
        job_description: str = "",
        resume_text: str = "",
        request_id: Optional[str] = None,
    ) -> None:
        """Initialize the shared state.

        Args:
            job_description: The job description.
            resume_text: The resume text.
            request_id: Optional request ID.
        """
        self.job_description = job_description
        self.resume_text = resume_text

        # Child agent results (populated by child agents)
        self.skill_results: Optional[SkillMatchingResult] = None
        self.experience_results: Optional[ExperienceScoringResult] = None
        self.project_results: Optional[ProjectRelevanceResult] = None
        self.bias_results: Optional[BiasDetectionResult] = None

        # Metadata
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
        self.request_id = request_id

    def update_timestamp(self) -> None:
        """Update the timestamp to current time."""
        self.updated_at = datetime.now().isoformat()

    def set_job_info(
        self,
        job_description: str,
        resume_text: str,
    ) -> None:
        """Set job description and resume text.

        Args:
            job_description: Job description text.
            resume_text: Resume text.
        """
        self.job_description = job_description
        self.resume_text = resume_text
        self.update_timestamp()

    def set_skill_results(
        self,
        results: SkillMatchingResult,
    ) -> None:
        """Set skill matching results.

        Args:
            results: Skill matching results.
        """
        self.skill_results = results
        self.update_timestamp()

    def set_experience_results(
        self,
        results: ExperienceScoringResult,
    ) -> None:
        """Set experience scoring results.

        Args:
            results: Experience scoring results.
        """
        self.experience_results = results
        self.update_timestamp()

    def set_project_results(
        self,
        results: ProjectRelevanceResult,
    ) -> None:
        """Set project relevance results.

        Args:
            results: Project relevance results.
        """
        self.project_results = results
        self.update_timestamp()

    def set_bias_results(
        self,
        results: BiasDetectionResult,
    ) -> None:
        """Set bias detection results.

        Args:
            results: Bias detection results.
        """
        self.bias_results = results
        self.update_timestamp()

    def get_skill_results_dict(self) -> Optional[Dict[str, Any]]:
        """Get skill results as dictionary.

        Returns:
            Skill results dictionary or None.
        """
        if self.skill_results:
            return self.skill_results.model_dump()
        return None

    def get_experience_results_dict(self) -> Optional[Dict[str, Any]]:
        """Get experience results as dictionary.

        Returns:
            Experience results dictionary or None.
        """
        if self.experience_results:
            return self.experience_results.model_dump()
        return None

    def get_project_results_dict(self) -> Optional[Dict[str, Any]]:
        """Get project results as dictionary.

        Returns:
            Project results dictionary or None.
        """
        if self.project_results:
            return self.project_results.model_dump()
        return None

    def get_bias_results_dict(self) -> Optional[Dict[str, Any]]:
        """Get bias results as dictionary.

        Returns:
            Bias results dictionary or None.
        """
        if self.bias_results:
            return self.bias_results.model_dump()
        return None

    def to_dict(self) -> Dict[str, Any]:
        """Convert shared state to dictionary.

        Returns:
            Dictionary representation of state.
        """
        return {
            "job_description": self.job_description,
            "resume_text": self.resume_text,
            "skill_results": self.get_skill_results_dict(),
            "experience_results": self.get_experience_results_dict(),
            "project_results": self.get_project_results_dict(),
            "bias_results": self.get_bias_results_dict(),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "request_id": self.request_id,
        }

    def to_json(self) -> str:
        """Convert shared state to JSON string.

        Returns:
            JSON string representation.
        """
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SharedState":
        """Create SharedState from dictionary.

        Args:
            data: Dictionary data.

        Returns:
            SharedState instance.
        """
        state = cls(
            job_description=data.get("job_description", ""),
            resume_text=data.get("resume_text", ""),
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat()),
            request_id=data.get("request_id"),
        )

        # Parse child agent results if present
        if data.get("skill_results"):
            state.skill_results = SkillMatchingResult(**data["skill_results"])
        if data.get("experience_results"):
            state.experience_results = ExperienceScoringResult(
                **data["experience_results"]
            )
        if data.get("project_results"):
            state.project_results = ProjectRelevanceResult(
                **data["project_results"]
            )
        if data.get("bias_results"):
            state.bias_results = BiasDetectionResult(**data["bias_results"])

        return state

    def reset(self) -> None:
        """Reset the shared state for a new request."""
        self.job_description = ""
        self.resume_text = ""
        self.skill_results = None
        self.experience_results = None
        self.project_results = None
        self.bias_results = None
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
        self.request_id = None

    def is_complete(self) -> bool:
        """Check if all child agents have completed their analysis.

        Returns:
            True if all results are available.
        """
        return (
            self.skill_results is not None
            and self.experience_results is not None
            and self.project_results is not None
            and self.bias_results is not None
        )

    def has_bias(self) -> bool:
        """Check if bias was detected.

        Returns:
            True if bias was detected.
        """
        if self.bias_results:
            return self.bias_results.bias_detected
        return False

    def get_final_score(self) -> float:
        """Calculate weighted final score from child agent results.

        Returns:
            Final weighted score (0.0 - 1.0).

        Weights:
            - Skill Match: 40%
            - Experience: 30%
            - Project Relevance: 30%
        """
        if not self.is_complete():
            return 0.0

        skill_score = (
            self.skill_results.skill_match_score
            if self.skill_results else 0.0
        )
        exp_score = (
            self.experience_results.experience_score
            if self.experience_results else 0.0
        )
        proj_score = (
            self.project_results.project_score
            if self.project_results else 0.0
        )

        final_score = (skill_score * 0.4) + (exp_score * 0.3) + (proj_score * 0.3)
        return round(final_score, 2)


class SharedStateManager:
    """Manager class for creating and managing SharedState instances.

    In a production environment, this could be extended to use
    Redis or another distributed cache for state sharing.
    """

    def __init__(self) -> None:
        """Initialize the state manager."""
        self._states: Dict[str, SharedState] = {}

    def create_state(
        self,
        request_id: Optional[str] = None,
    ) -> SharedState:
        """Create a new shared state for a request.

        Args:
            request_id: Optional request ID.

        Returns:
            New SharedState instance.
        """
        state_id = request_id or self._generate_request_id()
        state = SharedState(request_id=state_id)
        self._states[state_id] = state
        return state

    def get_state(self, request_id: str) -> Optional[SharedState]:
        """Get shared state by request ID.

        Args:
            request_id: The request ID.

        Returns:
            SharedState instance or None.
        """
        return self._states.get(request_id)

    def update_state(self, state: SharedState) -> None:
        """Update existing shared state.

        Args:
            state: The state to update.
        """
        if state.request_id:
            self._states[state.request_id] = state

    def delete_state(self, request_id: str) -> bool:
        """Delete shared state after completion.

        Args:
            request_id: The request ID.

        Returns:
            True if deletion was successful.
        """
        if request_id in self._states:
            del self._states[request_id]
            return True
        return False

    def _generate_request_id(self) -> str:
        """Generate a unique request ID.

        Returns:
            Request ID string.
        """
        return f"req_{uuid.uuid4().hex[:12]}"

    def list_states(self) -> list:
        """List all active state IDs.

        Returns:
            List of state IDs.
        """
        return list(self._states.keys())

    def clear_all(self) -> None:
        """Clear all states (use with caution)."""
        self._states.clear()


# Singleton instance for the shared state manager
_state_manager: Optional[SharedStateManager] = None


def get_state_manager() -> SharedStateManager:
    """Get or create the shared state manager singleton.

    Returns:
        SharedStateManager instance.
    """
    global _state_manager
    if _state_manager is None:
        _state_manager = SharedStateManager()
    return _state_manager


def reset_state_manager() -> None:
    """Reset the state manager singleton."""
    global _state_manager
    _state_manager = None


__all__ = [
    "SharedState",
    "SharedStateManager",
    "get_state_manager",
    "reset_state_manager",
]

