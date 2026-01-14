"""
Pytest configuration and fixtures for HR Resume Screening System tests
"""

import sys
import os
import pytest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.llm.grok_client import GroqClient, get_groq_client, reset_groq_client
from app.memory.shared_state import SharedState, SharedStateManager, get_state_manager, reset_state_manager


# =====================
# Sample Data Fixtures
# =====================

@pytest.fixture
def sample_job_description():
    """Sample job description for testing"""
    return """
We are looking for a Senior Software Engineer with expertise in Python, machine learning, and web development.

Key Requirements:
- 5+ years of experience in software development
- Strong proficiency in Python, including frameworks like FastAPI, Django, or Flask
- Experience with machine learning libraries (scikit-learn, TensorFlow, PyTorch)
- Knowledge of web technologies (HTML, CSS, JavaScript, React)
- Experience with databases (PostgreSQL, MongoDB)
- Familiarity with cloud platforms (AWS, GCP, Azure)
- Excellent problem-solving skills and ability to work in a team

Responsibilities:
- Design and develop scalable web applications
- Implement machine learning models for data analysis
- Collaborate with cross-functional teams
- Write clean, maintainable code
- Participate in code reviews and mentoring junior developers
"""


@pytest.fixture
def sample_resume():
    """Sample resume for testing"""
    return """
John Smith
Software Engineer

EXPERIENCE:
Senior Software Engineer | TechCorp Inc. | 2020 - Present
- Designed and developed scalable web applications using Python and FastAPI
- Implemented machine learning models for customer recommendation system using scikit-learn
- Led a team of 4 developers in building e-commerce platform
- Reduced API response time by 40% through optimization

Software Engineer | StartupXYZ | 2017 - 2020
- Developed RESTful APIs using Django and PostgreSQL
- Built real-time data processing pipeline using Apache Kafka
- Implemented frontend components using React and JavaScript

EDUCATION:
Bachelor of Science in Computer Science | University of Technology | 2013 - 2017

SKILLS:
- Programming: Python, JavaScript, Java
- Frameworks: FastAPI, Django, Flask, React
- Databases: PostgreSQL, MongoDB
- Cloud: AWS (EC2, S3, Lambda)
- Tools: Git, Docker, Kubernetes
"""


@pytest.fixture
def strong_resume():
    """Resume that should score highly"""
    return """
Jane Doe
Senior Software Engineer

EXPERIENCE:
Senior Software Engineer | FAANG Company | 2018 - Present
- 6+ years of software development experience
- Led development of production ML systems using PyTorch and TensorFlow
- Designed and deployed scalable microservices on AWS
- Mentored 10+ junior engineers
- Published papers on machine learning optimization

Software Engineer | BigTech Corp | 2015 - 2018
- Developed core product features using Python and FastAPI
- Built data pipelines processing 1TB+ daily
- Improved system reliability from 99% to 99.99%

EDUCATION:
M.S. Computer Science | Top University | 2015

SKILLS:
- Python, Machine Learning, Deep Learning
- AWS, GCP, Azure
- PostgreSQL, MongoDB, Redis
- Kubernetes, Docker, Terraform
"""


@pytest.fixture
def weak_resume():
    """Resume that should score poorly"""
    return """
John Developer
Junior Developer

EXPERIENCE:
Junior Developer | Small Company | 2022 - Present
- Built basic websites using HTML and CSS
- Simple JavaScript modifications

Intern | Local Business | 2021 - 2022
- Basic data entry tasks

EDUCATION:
High School Diploma | Local High School | 2018 - 2022

SKILLS:
- HTML, CSS
- Basic JavaScript
"""


@pytest.fixture
def mock_groq_client():
    """Mock Groq client for testing without API calls"""
    reset_groq_client()  # Reset any existing singleton
    client = GroqClient(mock_mode=True)
    return client


@pytest.fixture
def fresh_state_manager():
    """Fresh state manager for each test"""
    reset_state_manager()
    return get_state_manager()


@pytest.fixture
def sample_state(sample_job_description, sample_resume, fresh_state_manager):
    """Sample shared state for testing"""
    state = fresh_state_manager.create_state()
    state.set_job_info(sample_job_description, sample_resume)
    return state


# =====================
# API Request Fixtures
# =====================

@pytest.fixture
def hr_screening_request(sample_resume, sample_job_description):
    """Sample HR screening request payload"""
    return {
        "resume_text": sample_resume,
        "job_description": sample_job_description
    }


# =====================
# Expected Response Fixtures
# =====================

@pytest.fixture
def expected_skill_result():
    """Expected skill matching result structure"""
    return {
        "matched_skills": ["Python", "FastAPI", "Django", "PostgreSQL", "React"],
        "missing_skills": ["Kubernetes", "AWS"],
        "skill_match_score": pytest.approx(0.6, abs=0.1)
    }


@pytest.fixture
def expected_experience_result():
    """Expected experience scoring result structure"""
    return {
        "years_of_experience": pytest.approx(5.0, abs=2.0),
        "domain_relevance": "High",
        "experience_score": pytest.approx(0.7, abs=0.15)
    }


@pytest.fixture
def expected_project_result():
    """Expected project relevance result structure"""
    return {
        "relevant_projects": pytest.any(list),
        "project_score": pytest.approx(0.6, abs=0.2),
        "impact_level": "Medium"
    }


@pytest.fixture
def expected_bias_result():
    """Expected bias detection result structure"""
    return {
        "bias_detected": False,
        "bias_notes": ""
    }

