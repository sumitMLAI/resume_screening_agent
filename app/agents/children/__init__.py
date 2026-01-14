"""Child Agents Module.

Contains all child agents for the HR Resume Screening System.
"""

from app.agents.children.skill_matching_agent import (
    SkillMatchingAgent,
    run_skill_matching,
)
from app.agents.children.experience_scoring_agent import (
    ExperienceScoringAgent,
    run_experience_scoring,
)
from app.agents.children.project_relevance_agent import (
    ProjectRelevanceAgent,
    run_project_relevance,
)
from app.agents.children.bias_detection_agent import (
    BiasDetectionAgent,
    run_bias_detection,
)

__all__ = [
    "SkillMatchingAgent",
    "run_skill_matching",
    "ExperienceScoringAgent",
    "run_experience_scoring",
    "ProjectRelevanceAgent",
    "run_project_relevance",
    "BiasDetectionAgent",
    "run_bias_detection",
]

