"""
Tests for Pydantic Schemas
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.schemas.hr_request import (
    HRScreeningRequest,
    HRScreeningResponse,
    SkillMatchingResult,
    ExperienceScoringResult,
    ProjectRelevanceResult,
    BiasDetectionResult,
    RelevantProject,
    ShortlistDecision,
    DomainRelevance,
    ImpactLevel,
)


class TestSkillMatchingResult:
    """Test cases for SkillMatchingResult schema"""
    
    def test_create_valid_skill_result(self):
        """Test creating valid skill matching result"""
        result = SkillMatchingResult(
            matched_skills=["Python", "FastAPI"],
            missing_skills=["Kubernetes", "AWS"],
            skill_match_score=0.75
        )
        
        assert result.matched_skills == ["Python", "FastAPI"]
        assert result.missing_skills == ["Kubernetes", "AWS"]
        assert result.skill_match_score == 0.75
    
    def test_skill_result_to_dict(self):
        """Test converting skill result to dictionary"""
        result = SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=["AWS"],
            skill_match_score=0.6
        )
        
        data = result.model_dump()
        
        assert data["matched_skills"] == ["Python"]
        assert data["skill_match_score"] == 0.6
    
    def test_skill_result_from_dict(self):
        """Test creating skill result from dictionary"""
        data = {
            "matched_skills": ["Python", "Django"],
            "missing_skills": ["React"],
            "skill_match_score": 0.8
        }
        
        result = SkillMatchingResult(**data)
        
        assert result.matched_skills == ["Python", "Django"]
        assert result.skill_match_score == 0.8


class TestExperienceScoringResult:
    """Test cases for ExperienceScoringResult schema"""
    
    def test_create_valid_experience_result(self):
        """Test creating valid experience scoring result"""
        result = ExperienceScoringResult(
            years_of_experience=5.0,
            domain_relevance=DomainRelevance.HIGH,
            experience_score=0.85
        )
        
        assert result.years_of_experience == 5.0
        assert result.domain_relevance == DomainRelevance.HIGH
        assert result.experience_score == 0.85
    
    def test_experience_result_domain_relevance_enum(self):
        """Test domain relevance enum values"""
        assert DomainRelevance.LOW.value == "Low"
        assert DomainRelevance.MEDIUM.value == "Medium"
        assert DomainRelevance.HIGH.value == "High"


class TestProjectRelevanceResult:
    """Test cases for ProjectRelevanceResult schema"""
    
    def test_create_valid_project_result(self):
        """Test creating valid project relevance result"""
        project = RelevantProject(
            name="E-commerce Platform",
            description="Built scalable e-commerce solution",
            skills_demonstrated=["Python", "FastAPI", "PostgreSQL"]
        )
        
        result = ProjectRelevanceResult(
            relevant_projects=[project],
            project_score=0.75,
            impact_level=ImpactLevel.MEDIUM
        )
        
        assert len(result.relevant_projects) == 1
        assert result.relevant_projects[0].name == "E-commerce Platform"
        assert result.project_score == 0.75
        assert result.impact_level == ImpactLevel.MEDIUM
    
    def test_project_result_to_dict(self):
        """Test converting project result to dictionary"""
        project = RelevantProject(
            name="ML Pipeline",
            description="Data processing pipeline",
            skills_demonstrated=["Python", "TensorFlow"]
        )
        
        result = ProjectRelevanceResult(
            relevant_projects=[project],
            project_score=0.8,
            impact_level=ImpactLevel.HIGH
        )
        
        data = result.model_dump()
        
        assert len(data["relevant_projects"]) == 1
        assert data["project_score"] == 0.8
        assert data["impact_level"] == "High"


class TestBiasDetectionResult:
    """Test cases for BiasDetectionResult schema"""
    
    def test_create_valid_bias_result_no_bias(self):
        """Test creating bias result with no bias detected"""
        result = BiasDetectionResult(
            bias_detected=False,
            bias_notes=""
        )
        
        assert result.bias_detected is False
        assert result.bias_notes == ""
    
    def test_create_valid_bias_result_bias_detected(self):
        """Test creating bias result with bias detected"""
        result = BiasDetectionResult(
            bias_detected=True,
            bias_notes="Name indicates potential gender bias"
        )
        
        assert result.bias_detected is True
        assert "gender" in result.bias_notes.lower()


class TestHRScreeningRequest:
    """Test cases for HRScreeningRequest schema"""
    
    def test_create_valid_request(self):
        """Test creating valid HR screening request"""
        request = HRScreeningRequest(
            resume_text="Sample resume text",
            job_description="Sample job description"
        )
        
        assert request.resume_text == "Sample resume text"
        assert request.job_description == "Sample job description"
    
    def test_request_from_dict(self):
        """Test creating request from dictionary"""
        data = {
            "resume_text": "Resume content",
            "job_description": "Job requirements"
        }
        
        request = HRScreeningRequest(**data)
        
        assert request.resume_text == "Resume content"


class TestHRScreeningResponse:
    """Test cases for HRScreeningResponse schema"""
    
    def test_create_accept_response(self):
        """Test creating accept decision response"""
        response = HRScreeningResponse(
            final_score=0.75,
            shortlist=True,
            decision=ShortlistDecision.ACCEPT,
            reasoning=["Strong skill match", "Good experience"],
            skill_match_score=80.0,
            experience_score=70.0,
            project_score=75.0,
            bias_detected=False,
            matched_skills=["Python", "FastAPI"],
            missing_skills=["Kubernetes"]
        )
        
        assert response.final_score == 0.75
        assert response.shortlist is True
        assert response.decision == ShortlistDecision.ACCEPT
        assert len(response.reasoning) == 2
    
    def test_create_reject_response(self):
        """Test creating reject decision response"""
        response = HRScreeningResponse(
            final_score=0.35,
            shortlist=False,
            decision=ShortlistDecision.REJECT,
            reasoning=["Low skill match"],
            skill_match_score=40.0,
            experience_score=30.0,
            project_score=35.0,
            bias_detected=False
        )
        
        assert response.final_score == 0.35
        assert response.shortlist is False
        assert response.decision == ShortlistDecision.REJECT
    
    def test_create_review_response(self):
        """Test creating review decision response"""
        response = HRScreeningResponse(
            final_score=0.55,
            shortlist=False,
            decision=ShortlistDecision.REVIEW,
            reasoning=["Partial skill match"],
            skill_match_score=55.0,
            experience_score=50.0,
            project_score=60.0,
            bias_detected=False
        )
        
        assert response.final_score == 0.55
        assert response.decision == ShortlistDecision.REVIEW
    
    def test_response_with_bias(self):
        """Test response when bias is detected"""
        response = HRScreeningResponse(
            final_score=0.0,
            shortlist=False,
            decision=ShortlistDecision.REJECT,
            reasoning=["Bias detected - cannot proceed"],
            bias_detected=True,
            bias_notes="Potential name-based bias detected"
        )
        
        assert response.bias_detected is True
        assert response.decision == ShortlistDecision.REJECT
    
    def test_shortlist_decision_enum(self):
        """Test shortlist decision enum values"""
        assert ShortlistDecision.ACCEPT.value == "Accept"
        assert ShortlistDecision.REJECT.value == "Reject"
        assert ShortlistDecision.REVIEW.value == "Review"
    
    def test_response_to_dict(self):
        """Test converting response to dictionary"""
        response = HRScreeningResponse(
            final_score=0.7,
            shortlist=True,
            decision=ShortlistDecision.ACCEPT,
            reasoning=["Good match"]
        )
        
        data = response.model_dump()
        
        assert data["final_score"] == 0.7
        assert data["shortlist"] is True
        assert data["decision"] == "Accept"

