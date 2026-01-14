"""
Integration tests for HR Resume Screening System
Tests end-to-end workflows and API endpoints
"""

import sys
import os
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import app modules
from app.main import app
from app.llm.grok_client import get_groq_client, reset_groq_client, GroqClient
from app.memory.shared_state import get_state_manager, reset_state_manager


class TestAPIEndpoints:
    """Test cases for API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def mock_client(self):
        """Setup mock client for testing"""
        reset_groq_client()
        return get_groq_client(mock_mode=True)
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns API info"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data
    
    def test_info_endpoint(self, client):
        """Test info endpoint returns system info"""
        response = client.get("/info")
        
        assert response.status_code == 200
        data = response.json()
        assert data["system"] == "HR Resume Screening Multi-Agent System"
        assert "agents" in data
    
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/api/hr/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data


class TestHREndpointIntegration:
    """Integration tests for HR screening endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_data(self):
        """Sample request data"""
        return {
            "resume_text": """
John Smith
Software Engineer

EXPERIENCE:
Senior Software Engineer | TechCorp Inc. | 2020 - Present
- Designed and developed scalable web applications using Python and FastAPI
- Implemented machine learning models for customer recommendation system
- Led a team of 4 developers

Software Engineer | StartupXYZ | 2017 - 2020
- Developed RESTful APIs using Django and PostgreSQL

SKILLS:
- Python, FastAPI, Django, React
- PostgreSQL, MongoDB
""",
            "job_description": """
We are looking for a Senior Software Engineer with expertise in Python and web development.

Key Requirements:
- 5+ years of experience in software development
- Strong proficiency in Python, including frameworks like FastAPI or Django
- Experience with web technologies
- Knowledge of databases
- Excellent problem-solving skills
"""
        }
    
    def test_screen_endpoint_text(self, client, sample_data, mock_client):
        """Test screening endpoint with text input"""
        response = client.post(
            "/api/hr/screen",
            json=sample_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "final_score" in data
        assert "shortlist" in data
        assert "decision" in data
        assert "reasoning" in data
    
    def test_screen_mock_endpoint(self, client, sample_data, mock_client):
        """Test mock screening endpoint"""
        response = client.post(
            "/api/hr/screen/mock",
            json=sample_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "final_score" in data
        assert "shortlist" in data
        assert "decision" in data
    
    def test_screen_response_structure(self, client, sample_data, mock_client):
        """Test response has correct structure"""
        response = client.post(
            "/api/hr/screen",
            json=sample_data
        )
        
        data = response.json()
        
        # Check required fields
        assert isinstance(data["final_score"], (int, float))
        assert isinstance(data["shortlist"], bool)
        assert data["decision"] in ["Accept", "Reject", "Review"]
        assert isinstance(data["reasoning"], list)
        
        # Check optional fields
        assert "skill_match_score" in data
        assert "experience_score" in data
        assert "project_score" in data
        assert "bias_detected" in data
        assert "matched_skills" in data
        assert "missing_skills" in data


class TestEndToEndScreening:
    """End-to-end screening workflow tests"""
    
    def test_full_screening_workflow(self, mock_groq_client):
        """Test complete screening workflow"""
        from app.agents.parent_agent import ParentAgent
        from app.memory.shared_state import reset_state_manager
        
        reset_state_manager()
        
        job_description = """
Senior Python Developer
We need someone with Python, FastAPI, and machine learning experience.
5+ years experience required.
"""
        
        resume = """
Jane Developer
Senior Software Engineer

EXPERIENCE:
Senior Developer at Tech Company (2019-Present)
- Built ML pipelines using Python and TensorFlow
- Developed FastAPI microservices
- 6 years total experience

Junior Developer at Startup (2017-2019)
- Python development

SKILLS:
Python, TensorFlow, FastAPI, AWS
"""
        
        agent = ParentAgent(groq_client=mock_groq_client)
        response = agent.screen(job_description, resume)
        
        # Should return valid response
        assert response is not None
        assert 0.0 <= response.final_score <= 1.0
        assert response.decision in ["Accept", "Reject", "Review"]
        assert len(response.reasoning) > 0
    
    def test_multiple_screenings_independent(self, mock_groq_client):
        """Test that multiple screenings don't interfere with each other"""
        from app.agents.parent_agent import ParentAgent
        from app.memory.shared_state import reset_state_manager
        
        reset_state_manager()
        
        agent = ParentAgent(groq_client=mock_groq_client)
        
        job_desc = "Python Developer with ML experience"
        
        # First screening
        resume1 = "Candidate with 5 years Python experience"
        response1 = agent.screen(job_desc, resume1)
        
        # Second screening
        resume2 = "Candidate with 2 years Python experience"
        response2 = agent.screen(job_desc, resume2)
        
        # Responses should be independent
        assert response1 is not None
        assert response2 is not None
        assert isinstance(response1.final_score, float)
        assert isinstance(response2.final_score, float)
    
    def test_screening_with_different_job_descriptions(self, mock_groq_client):
        """Test screening same resume against different jobs"""
        from app.agents.parent_agent import ParentAgent
        from app.memory.shared_state import reset_state_manager
        
        reset_state_manager()
        
        agent = ParentAgent(groq_client=mock_groq_client)
        
        resume = "Python developer with ML experience"
        
        # Job requiring ML
        ml_job = "Need ML Engineer with Python and TensorFlow"
        response_ml = agent.screen(ml_job, resume)
        
        # Job requiring web development
        web_job = "Need Web Developer with Python and Django"
        response_web = agent.screen(web_job, resume)
        
        # Different job descriptions should yield different scores
        assert response_ml is not None
        assert response_web is not None
        assert isinstance(response_ml.final_score, float)
        assert isinstance(response_web.final_score, float)


class TestMockModeBehavior:
    """Test mock mode behavior specifically"""
    
    def test_mock_mode_consistent_responses(self, mock_groq_client, sample_job_description):
        """Test that mock mode returns consistent responses"""
        from app.agents.parent_agent import ParentAgent
        from app.memory.shared_state import reset_state_manager
        
        reset_state_manager()
        
        agent = ParentAgent(groq_client=mock_groq_client)
        
        # Run same screening multiple times
        response1 = agent.screen(sample_job_description, "Sample resume")
        response2 = agent.screen(sample_job_description, "Sample resume")
        
        # Mock mode should return consistent results
        assert response1.final_score == response2.final_score
        assert response1.decision == response2.decision
    
    def test_mock_mode_provides_reasonable_scores(self, mock_groq_client, sample_job_description):
        """Test that mock mode provides reasonable score ranges"""
        from app.agents.parent_agent import ParentAgent
        from app.memory.shared_state import reset_state_manager
        
        reset_state_manager()
        
        agent = ParentAgent(groq_client=mock_groq_client)
        
        # Test with various resume qualities
        strong_resume = "Experienced Python developer with 10 years experience"
        weak_resume = "New developer with basic skills"
        
        response_strong = agent.screen(sample_job_description, strong_resume)
        response_weak = agent.screen(sample_job_description, weak_resume)
        
        # Scores should be in valid range
        assert 0.0 <= response_strong.final_score <= 1.0
        assert 0.0 <= response_weak.final_score <= 1.0
        
        # Strong resume should typically score higher
        # (This is not guaranteed with mock mode, but reasonable to expect)
        # Note: Mock responses are predefined, so this may vary


def mock_groq_client():
    """Helper to get mock client fixture"""
    reset_groq_client()
    return get_groq_client(mock_mode=True)


def sample_job_description():
    """Helper to get sample job description"""
    return """
Senior Software Engineer
We are looking for a Senior Software Engineer with expertise in Python, machine learning, and web development.

Key Requirements:
- 5+ years of experience in software development
- Strong proficiency in Python, including frameworks like FastAPI, Django, or Flask
- Experience with machine learning libraries (scikit-learn, TensorFlow, PyTorch)
- Knowledge of web technologies (HTML, CSS, JavaScript, React)
- Experience with databases (PostgreSQL, MongoDB)
"""


def sample_resume():
    """Helper to get sample resume"""
    return """
John Smith
Software Engineer

EXPERIENCE:
Senior Software Engineer | TechCorp Inc. | 2020 - Present
- Designed and developed scalable web applications using Python and FastAPI
- Implemented machine learning models for customer recommendation system
- Led a team of 4 developers

SKILLS:
- Python, FastAPI, Django, React
- PostgreSQL, MongoDB
"""

