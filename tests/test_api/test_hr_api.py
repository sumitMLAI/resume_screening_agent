"""
Tests for HR Screening API Endpoints
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.llm.grok_client import reset_groq_client
from app.memory.shared_state import reset_state_manager


@pytest.fixture
def client():
    """Create a test client"""
    # Reset all singletons before test
    reset_groq_client()
    reset_state_manager()
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Cleanup after test
    reset_groq_client()
    reset_state_manager()


@pytest.fixture
def sample_request():
    """Sample request data for testing"""
    return {
        "resume_text": """
        John Doe
        Software Engineer with 5 years of experience in Python, FastAPI, and PostgreSQL.
        Led development of e-commerce platform serving 100k users.
        Strong experience with cloud technologies and microservices architecture.
        """,
        "job_description": """
        Senior Software Engineer
        Requirements:
        - 5+ years of Python development
        - Experience with FastAPI or similar frameworks
        - Database experience (PostgreSQL)
        - Cloud platform experience (AWS/GCP)
        - Microservices architecture
        """
    }


class TestHealthEndpoints:
    """Test health check and info endpoints"""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns API info"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "HR Resume Screening System"
        assert "endpoints" in data
    
    def test_info_endpoint(self, client):
        """Test info endpoint returns system details"""
        response = client.get("/info")
        
        assert response.status_code == 200
        data = response.json()
        assert data["system"] == "HR Resume Screening Multi-Agent System"
        assert "agents" in data
    
    def test_hr_health_endpoint(self, client):
        """Test HR health check endpoint"""
        response = client.get("/api/hr/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "HR Resume Screening API"


class TestHRScreeningEndpoint:
    """Test HR screening endpoint"""
    
    def test_screen_endpoint_mock(self, client, sample_request):
        """Test screening with mock LLM responses"""
        response = client.post("/api/hr/screen/mock", json=sample_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check required fields
        assert "final_score" in data
        assert "shortlist" in data
        assert "decision" in data
        assert "reasoning" in data
        
        # Check value ranges
        assert 0.0 <= data["final_score"] <= 1.0
        assert isinstance(data["shortlist"], bool)
        assert data["decision"] in ["Accept", "Reject", "Review"]
        assert isinstance(data["reasoning"], list)
    
    def test_screen_endpoint_validation_empty_resume(self, client):
        """Test that empty resume returns 400 error"""
        response = client.post("/api/hr/screen/mock", json={
            "resume_text": "",
            "job_description": "Test JD"
        })
        
        assert response.status_code == 400
    
    def test_screen_endpoint_validation_empty_job(self, client):
        """Test that empty job description returns 400 error"""
        response = client.post("/api/hr/screen/mock", json={
            "resume_text": "Test Resume",
            "job_description": ""
        })
        
        assert response.status_code == 400
    
    def test_screen_endpoint_validation_missing_fields(self, client):
        """Test that missing fields return 400 error"""
        response = client.post("/api/hr/screen/mock", json={
            "resume_text": "Test Resume"
        })
        
        assert response.status_code == 422  # Validation error
    
    def test_reset_endpoint(self, client):
        """Test reset endpoint"""
        response = client.post("/api/hr/reset")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "reset"
    
    def test_response_includes_detailed_scores(self, client, sample_request):
        """Test that response includes detailed breakdown"""
        response = client.post("/api/hr/screen/mock", json=sample_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check detailed breakdown fields
        assert "skill_match_score" in data
        assert "experience_score" in data
        assert "project_score" in data
        assert "bias_detected" in data
        assert "matched_skills" in data
        assert "missing_skills" in data


class TestMockVsReal:
    """Test comparison between mock and real endpoints"""
    
    def test_mock_always_returns_response(self, client, sample_request):
        """Test that mock endpoint always returns a valid response"""
        response = client.post("/api/hr/screen/mock", json=sample_request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Mock should always return shortlist=True
        assert data["shortlist"] is True
        assert data["decision"] == "Accept"

