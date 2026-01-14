"""
LangGraph State Schema for HR Resume Screening Multi-Agent System
Defines the state structure for LangGraph workflow
"""

import sys
import os

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from typing import Dict, Any, List, Optional
from typing_extensions import TypedDict, Annotated
from pydantic import BaseModel


# =====================
# Pydantic Schemas (re-exported from hr_request)
# =====================

try:
    from app.schemas.hr_request import (
        SkillMatchingResult,
        ExperienceScoringResult,
        ProjectRelevanceResult,
        BiasDetectionResult,
        ShortlistDecision,
    )
except ImportError:
    # Fallback for direct execution
    from pydantic import BaseModel
    from typing import List
    from enum import Enum

    class ShortlistDecision(str, Enum):
        ACCEPT = "Accept"
        REJECT = "Reject"
        REVIEW = "Review"

    class SkillMatchingResult(BaseModel):
        matched_skills: List[str]
        missing_skills: List[str]
        skill_match_score: float

    class ExperienceScoringResult(BaseModel):
        years_of_experience: float
        domain_relevance: str
        experience_score: float

    class RelevantProject(BaseModel):
        name: str
        description: str
        skills_demonstrated: List[str]

    class ProjectRelevanceResult(BaseModel):
        relevant_projects: List[RelevantProject]
        project_score: float
        impact_level: str

    class BiasDetectionResult(BaseModel):
        bias_detected: bool
        bias_notes: str


# =====================
# LangGraph State (TypedDict for type hints)
# =====================

class HRAgentState(TypedDict, total=False):
    """
    State for LangGraph HR Resume Screening workflow.
    
    All fields are optional to allow incremental state updates.
    """
    # Core inputs
    job_description: str
    resume_text: str
    
    # Agent results
    skill_results: Optional[SkillMatchingResult]
    experience_results: Optional[ExperienceScoringResult]
    project_results: Optional[ProjectRelevanceResult]
    bias_results: Optional[BiasDetectionResult]
    
    # Intermediate values
    matched_skills: List[str]
    missing_skills: List[str]
    skill_match_score: float
    years_of_experience: float
    domain_relevance: str
    experience_score: float
    relevant_projects: List[Dict[str, Any]]
    project_score: float
    impact_level: str
    bias_detected: bool
    bias_notes: str
    
    # Final decision
    final_score: float
    shortlist: bool
    decision: ShortlistDecision
    reasoning: List[str]
    
    # Metadata
    messages: List[Dict[str, str]]  # For LangGraph checkpoints


# =====================
# State Update Functions
# =====================

def create_initial_state(job_description: str, resume_text: str) -> HRAgentState:
    """
    Create initial state for a new screening request.
    
    Args:
        job_description: The job requirements
        resume_text: The candidate's resume
        
    Returns:
        Initial state dictionary
    """
    return {
        "job_description": job_description,
        "resume_text": resume_text,
        "messages": [],
    }


def aggregate_results(state: HRAgentState) -> HRAgentState:
    """
    Aggregate all agent results and produce final decision.
    
    Args:
        state: Current state with all agent results
        
    Returns:
        Updated state with final_score, decision, and reasoning
    """
    # Get values with defaults
    skill_score = state.get("skill_match_score", 0.0) or 0.0
    exp_score = state.get("experience_score", 0.0) or 0.0
    proj_score = state.get("project_score", 0.0) or 0.0
    bias_detected = state.get("bias_detected", False) or False
    
    # Calculate weighted final score
    # Weights: Skill 40%, Experience 30%, Project 30%
    final_score = (skill_score * 0.4) + (exp_score * 0.3) + (proj_score * 0.3)
    final_score = round(final_score, 2)
    
    # Determine shortlisting based on rules
    shortlist = not bias_detected and final_score >= 0.6
    
    # Determine decision
    if bias_detected:
        decision = ShortlistDecision.REJECT
        reasoning = ["Bias detected - cannot proceed with hiring consideration"]
    elif final_score >= 0.7:
        decision = ShortlistDecision.ACCEPT
        reasoning = _build_accept_reasoning(state)
    elif final_score >= 0.5:
        decision = ShortlistDecision.REVIEW
        reasoning = _build_review_reasoning(state)
    else:
        decision = ShortlistDecision.REJECT
        reasoning = _build_reject_reasoning(state)
    
    # Add bias note if applicable
    bias_notes = state.get("bias_notes", "")
    if bias_notes:
        reasoning.append(f"Bias Note: {bias_notes}")
    
    return {
        "final_score": final_score,
        "shortlist": shortlist,
        "decision": decision.value if isinstance(decision, ShortlistDecision) else decision,
        "reasoning": reasoning,
    }


def _build_accept_reasoning(state: HRAgentState) -> List[str]:
    """Build reasoning for acceptance"""
    reasoning = []
    
    skill_score = state.get("skill_match_score", 0)
    if skill_score:
        reasoning.append(f"Strong skill match ({int(skill_score * 100)}%)")
    
    years = state.get("years_of_experience", 0)
    if years:
        reasoning.append(f"Good experience level ({years:.1f} years)")
    
    domain = state.get("domain_relevance", "")
    if domain:
        reasoning.append(f"Domain relevance: {domain}")
    
    impact = state.get("impact_level", "")
    if impact:
        reasoning.append(f"Relevant project experience with {impact} impact")
    
    return reasoning


def _build_review_reasoning(state: HRAgentState) -> List[str]:
    """Build reasoning for review needed"""
    reasoning = []
    
    skill_score = state.get("skill_match_score", 0)
    if skill_score:
        reasoning.append(f"Partial skill match ({int(skill_score * 100)}%)")
    
    missing = state.get("missing_skills", [])
    if missing:
        reasoning.append(f"Missing skills to address: {', '.join(missing[:3])}")
    
    exp_score = state.get("experience_score", 0)
    if exp_score:
        reasoning.append(f"Experience score: {int(exp_score * 100)}%")
    
    reasoning.append("Project experience may need further evaluation")
    
    return reasoning


def _build_reject_reasoning(state: HRAgentState) -> List[str]:
    """Build reasoning for rejection"""
    reasoning = []
    
    skill_score = state.get("skill_match_score", 0)
    if skill_score:
        reasoning.append(f"Low skill match ({int(skill_score * 100)}%)")
    
    missing = state.get("missing_skills", [])
    if missing:
        reasoning.append(f"Critical missing skills: {', '.join(missing[:3])}")
    
    years = state.get("years_of_experience", 0)
    if years:
        reasoning.append(f"Insufficient experience ({years:.1f} years)")
    
    reasoning.append("Limited relevant project experience")
    
    return reasoning

