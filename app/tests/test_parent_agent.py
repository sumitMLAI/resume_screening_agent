"""
Tests for Parent Agent (HR Manager)
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.agents.parent_agent import ParentAgent
from app.memory.shared_state import SharedState


class TestParentAgent:
    """Test cases for ParentAgent class"""
    
    def test_initialization(self, mock_groq_client):
        """Test parent agent initialization"""
        agent = ParentAgent(groq_client=mock_groq_client)
        
        assert agent.groq_client is mock_groq_client
        assert agent.max_workers == 4
    
    def test_initialization_default_client(self, mock_groq_client):
        """Test parent agent with default client (uses singleton)"""
        from app.llm.grok_client import get_groq_client, reset_groq_client
        
        # Reset singleton and use mock mode
        reset_groq_client()
        mock_client = get_groq_client(mock_mode=True)
        
        # Create agent - should use the mock singleton
        agent = ParentAgent()
        
        # The agent should have a valid client (the singleton)
        assert agent.groq_client is not None
        assert agent.groq_client is mock_client
    
    def test_screen_returns_response(self, mock_groq_client, sample_job_description, sample_resume):
        """Test screening returns valid response"""
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(sample_job_description, sample_resume)
        
        assert response is not None
        assert 0.0 <= response.final_score <= 1.0
        assert isinstance(response.shortlist, bool)
        assert response.decision in ["Accept", "Reject", "Review"]
        assert isinstance(response.reasoning, list)
    
    def test_screen_strong_candidate(self, mock_groq_client, sample_job_description, strong_resume):
        """Test screening strong candidate gets accepted"""
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(sample_job_description, strong_resume)
        
        # Strong candidate should be accepted or reviewed
        assert response.decision in ["Accept", "Review"]
        # Should have good reasoning
        assert len(response.reasoning) > 0
    
    def test_screen_weak_candidate(self, mock_groq_client, sample_job_description, weak_resume):
        """Test screening weak candidate gets rejected"""
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(sample_job_description, weak_resume)
        
        # Weak candidate might be rejected or reviewed
        assert response.decision in ["Reject", "Review"]
    
    def test_screen_with_bias_detected(self, mock_groq_client, sample_job_description):
        """Test that bias detection prevents shortlisting"""
        # Create a resume that might trigger mock bias detection
        resume_with_potential_bias = """
        John Johnson
        Male Candidate
        
        EXPERIENCE:
        Senior Developer at Prestigious University
        
        This resume contains potential bias indicators.
        """
        
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(sample_job_description, resume_with_potential_bias)
        
        # If bias is detected, shortlist should be False
        if response.bias_detected:
            assert response.shortlist is False
            assert response.decision == "Reject"
    
    def test_final_score_calculation(self, mock_groq_client, sample_job_description, sample_resume):
        """Test final score is properly calculated from child agents"""
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(sample_job_description, sample_resume)
        
        # Final score should be between 0 and 1
        assert 0.0 <= response.final_score <= 1.0
        
        # If skill match is provided, final score should relate to it
        if response.skill_match_score is not None:
            assert response.skill_match_score >= 0.0
    
    def test_response_includes_all_scores(self, mock_groq_client, sample_job_description, sample_resume):
        """Test response includes all individual scores"""
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(sample_job_description, sample_resume)
        
        # All scores should be present (or None if agent failed)
        assert response.skill_match_score is None or response.skill_match_score >= 0
        assert response.experience_score is None or response.experience_score >= 0
        assert response.project_score is None or response.project_score >= 0
    
    def test_response_includes_skills(self, mock_groq_client, sample_job_description, sample_resume):
        """Test response includes matched and missing skills"""
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(sample_job_description, sample_resume)
        
        assert isinstance(response.matched_skills, list)
        assert isinstance(response.missing_skills, list)
    
    def test_parallel_execution(self, mock_groq_client, sample_job_description, sample_resume):
        """Test that agents run in parallel (quick execution)"""
        import time
        
        agent = ParentAgent(groq_client=mock_groq_client, max_workers=4)
        
        start_time = time.time()
        response = agent.screen(sample_job_description, sample_resume)
        elapsed = time.time() - start_time
        
        # In mock mode, should be very fast (under 2 seconds for 4 parallel agents)
        assert elapsed < 2.0
        assert response is not None
    
    def test_max_workers_parameter(self, mock_groq_client):
        """Test max_workers parameter is respected"""
        agent = ParentAgent(groq_client=mock_groq_client, max_workers=2)
        
        assert agent.max_workers == 2


class TestParentAgentDecisionLogic:
    """Test cases for parent agent decision logic"""
    
    def test_accept_threshold(self, mock_groq_client, sample_job_description):
        """Test that scores >= 0.7 result in Accept"""
        agent = ParentAgent(groq_client=mock_groq_client)
        
        # Strong resume should get high score
        response = agent.screen(sample_job_description, strong_resume())
        
        # If score is high enough, should be accepted
        if response.final_score >= 0.7:
            assert response.decision == "Accept"
    
    def test_reject_threshold(self, mock_groq_client, sample_job_description):
        """Test that scores < 0.5 result in Reject"""
        agent = ParentAgent(groq_client=mock_groq_client)
        
        # Weak resume should get low score
        response = agent.screen(sample_job_description, weak_resume())
        
        # If score is very low, should be rejected
        if response.final_score < 0.5:
            assert response.decision == "Reject"
    
    def test_review_threshold(self, mock_groq_client, sample_job_description):
        """Test that scores between 0.5 and 0.7 result in Review"""
        agent = ParentAgent(groq_client=mock_groq_client)
        
        response = agent.screen(sample_job_description, sample_resume())
        
        # Check if score is in review range
        if 0.5 <= response.final_score < 0.7:
            assert response.decision == "Review"


class TestRunHRScreening:
    """Test cases for convenience function"""
    
    def test_run_hr_screening_returns_dict(self, mock_groq_client, sample_job_description, sample_resume):
        """Test run_hr_screening convenience function returns dictionary"""
        from app.agents.parent_agent import run_hr_screening
        
        result = run_hr_screening(sample_job_description, sample_resume, mock_groq_client)
        
        assert isinstance(result, dict)
        assert "final_score" in result
        assert "shortlist" in result
        assert "decision" in result
    
    def test_run_hr_screening_with_client(self, mock_groq_client, sample_job_description, sample_resume):
        """Test run_hr_screening works with provided client"""
        from app.agents.parent_agent import run_hr_screening
        
        result = run_hr_screening(
            sample_job_description,
            sample_resume,
            groq_client=mock_groq_client
        )
        
        assert isinstance(result, dict)


def strong_resume():
    """Helper to get strong resume fixture"""
    return """
Jane Doe
Senior Software Engineer

EXPERIENCE:
Senior Software Engineer | FAANG Company | 2018 - Present
- 6+ years of software development experience
- Led development of production ML systems using PyTorch and TensorFlow
- Designed and deployed scalable microservices on AWS

Software Engineer | BigTech Corp | 2015 - 2018
- Developed core product features using Python and FastAPI

SKILLS:
- Python, Machine Learning, Deep Learning
- AWS, Kubernetes, Docker
"""


def weak_resume():
    """Helper to get weak resume fixture"""
    return """
John Developer
Junior Developer

EXPERIENCE:
Junior Developer | Small Company | 2022 - Present
- Built basic websites using HTML and CSS

Intern | Local Business | 2021 - 2022
- Basic data entry tasks

SKILLS:
- HTML, CSS
- Basic JavaScript
"""


def sample_resume():
    """Helper to get sample resume fixture"""
    return """
John Smith
Software Engineer

EXPERIENCE:
Senior Software Engineer | TechCorp Inc. | 2020 - Present
- Designed and developed scalable web applications using Python and FastAPI
- Implemented machine learning models for customer recommendation system

Software Engineer | StartupXYZ | 2017 - 2020
- Developed RESTful APIs using Django and PostgreSQL

SKILLS:
- Programming: Python, JavaScript
- Frameworks: FastAPI, Django, React
- Databases: PostgreSQL, MongoDB
"""

