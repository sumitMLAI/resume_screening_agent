"""
Pydantic Schemas for HR Resume Screening API
"""

import sys
import os

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pydantic import BaseModel
from typing import List, Optional
from enum import Enum


# =====================
# REQUEST SCHEMAS
# =====================

class HRScreeningRequest(BaseModel):
    """Request schema for HR screening endpoint"""
    resume_text: str
    job_description: str


# =====================
# RESPONSE SCHEMAS
# =====================

class ShortlistDecision(str, Enum):
    """Enum for shortlisting decisions"""
    ACCEPT = "Accept"
    REJECT = "Reject"
    REVIEW = "Review"


class DomainRelevance(str, Enum):
    """Enum for domain relevance levels"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ImpactLevel(str, Enum):
    """Enum for impact levels"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class SkillMatchingResult(BaseModel):
    """Schema for skill matching agent output"""
    matched_skills: List[str]
    missing_skills: List[str]
    skill_match_score: float


class ExperienceScoringResult(BaseModel):
    """Schema for experience scoring agent output"""
    years_of_experience: float
    domain_relevance: DomainRelevance
    experience_score: float


class RelevantProject(BaseModel):
    """Schema for a relevant project"""
    name: str
    description: str
    skills_demonstrated: List[str]


class ProjectRelevanceResult(BaseModel):
    """Schema for project relevance agent output"""
    relevant_projects: List[RelevantProject]
    project_score: float
    impact_level: ImpactLevel


class BiasDetectionResult(BaseModel):
    """Schema for bias detection agent output"""
    bias_detected: bool
    bias_notes: str


class HRScreeningResponse(BaseModel):
    """Response schema for HR screening endpoint"""
    final_score: float
    shortlist: bool
    decision: ShortlistDecision
    reasoning: List[str]
    
    # Detailed breakdown (optional, for transparency)
    skill_match_score: Optional[float] = None
    experience_score: Optional[float] = None
    project_score: Optional[float] = None
    bias_detected: Optional[bool] = None
    matched_skills: Optional[List[str]] = None
    missing_skills: Optional[List[str]] = None


# =====================
# SHARED STATE SCHEMAS
# =====================

class AgentState(BaseModel):
    """Schema for shared state between agents"""
    job_description: str
    resume_text: str
    skill_results: Optional[SkillMatchingResult] = None
    experience_results: Optional[ExperienceScoringResult] = None
    project_results: Optional[ProjectRelevanceResult] = None
    bias_results: Optional[BiasDetectionResult] = None


class ConversationMessage(BaseModel):
    """Schema for conversation history messages"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None


class ConversationHistory(BaseModel):
    """Schema for conversation history"""
    messages: List[ConversationMessage]
    max_history: int = 10
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message and maintain max history size"""
        self.messages.append(ConversationMessage(role=role, content=content))
        # Keep only last N messages
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
    
    def get_last_n_messages(self, n: int = 10) -> List[dict]:
        """Get last N messages as list of dicts"""
        messages = self.messages[-n:]
        return [{"role": m.role, "content": m.content} for m in messages]

