"""
Tests for Shared State Management
"""

import pytest
import json

from app.memory.shared_state import SharedState, SharedStateManager, get_state_manager, reset_state_manager
from app.schemas.hr_request import SkillMatchingResult, ExperienceScoringResult, ProjectRelevanceResult, BiasDetectionResult


class TestSharedState:
    """Test cases for SharedState"""
    
    def setup_method(self):
        """Reset state manager before each test"""
        reset_state_manager()
    
    def teardown_method(self):
        """Cleanup after each test"""
        reset_state_manager()
    
    def test_create_empty_state(self):
        """Test creating an empty shared state"""
        state = SharedState()
        assert state.job_description == ""
        assert state.resume_text == ""
        assert state.skill_results is None
        assert state.experience_results is None
        assert state.project_results is None
        assert state.bias_results is None
    
    def test_set_job_info(self):
        """Test setting job description and resume"""
        state = SharedState()
        state.set_job_info("Test JD", "Test Resume")
        
        assert state.job_description == "Test JD"
        assert state.resume_text == "Test Resume"
        assert state.updated_at != state.created_at
    
    def test_set_skill_results(self):
        """Test setting skill matching results"""
        state = SharedState()
        result = SkillMatchingResult(
            matched_skills=["Python", "FastAPI"],
            missing_skills=["Kubernetes"],
            skill_match_score=0.75
        )
        state.set_skill_results(result)
        
        assert state.skill_results == result
        assert state.skill_results.matched_skills == ["Python", "FastAPI"]
    
    def test_set_experience_results(self):
        """Test setting experience scoring results"""
        state = SharedState()
        result = ExperienceScoringResult(
            years_of_experience=5.0,
            domain_relevance="High",
            experience_score=0.8
        )
        state.set_experience_results(result)
        
        assert state.experience_results == result
        assert state.experience_results.years_of_experience == 5.0
    
    def test_set_project_results(self):
        """Test setting project relevance results"""
        state = SharedState()
        result = ProjectRelevanceResult(
            relevant_projects=[],
            project_score=0.7,
            impact_level="Medium"
        )
        state.set_project_results(result)
        
        assert state.project_results == result
        assert state.project_results.project_score == 0.7
    
    def test_set_bias_results(self):
        """Test setting bias detection results"""
        state = SharedState()
        result = BiasDetectionResult(bias_detected=False, bias_notes="")
        state.set_bias_results(result)
        
        assert state.bias_results == result
        assert state.bias_results.bias_detected is False
    
    def test_is_complete(self):
        """Test is_complete method"""
        state = SharedState()
        
        # Initially not complete
        assert state.is_complete() is False
        
        # Add skill results
        state.set_skill_results(SkillMatchingResult(
            matched_skills=[],
            missing_skills=[],
            skill_match_score=0.5
        ))
        assert state.is_complete() is False
        
        # Add experience results
        state.set_experience_results(ExperienceScoringResult(
            years_of_experience=0.0,
            domain_relevance="Low",
            experience_score=0.0
        ))
        assert state.is_complete() is False
        
        # Add project results
        state.set_project_results(ProjectRelevanceResult(
            relevant_projects=[],
            project_score=0.0,
            impact_level="Low"
        ))
        assert state.is_complete() is False
        
        # Add bias results - now complete
        state.set_bias_results(BiasDetectionResult(
            bias_detected=False,
            bias_notes=""
        ))
        assert state.is_complete() is True
    
    def test_has_bias(self):
        """Test has_bias method"""
        state = SharedState()
        assert state.has_bias() is False
        
        state.set_bias_results(BiasDetectionResult(bias_detected=False, bias_notes=""))
        assert state.has_bias() is False
        
        state.set_bias_results(BiasDetectionResult(bias_detected=True, bias_notes="Test bias"))
        assert state.has_bias() is True
    
    def test_get_final_score(self):
        """Test weighted final score calculation"""
        state = SharedState()
        
        # Initially 0
        assert state.get_final_score() == 0.0
        
        # Add all results
        state.set_skill_results(SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=[],
            skill_match_score=1.0  # 100%
        ))
        state.set_experience_results(ExperienceScoringResult(
            years_of_experience=10.0,
            domain_relevance="High",
            experience_score=0.8  # 80%
        ))
        state.set_project_results(ProjectRelevanceResult(
            relevant_projects=[],
            project_score=0.6,  # 60%
            impact_level="Medium"
        ))
        state.set_bias_results(BiasDetectionResult(bias_detected=False, bias_notes=""))
        
        # Expected: (1.0 * 0.4) + (0.8 * 0.3) + (0.6 * 0.3) = 0.4 + 0.24 + 0.18 = 0.82
        assert state.get_final_score() == 0.82
    
    def test_to_dict(self):
        """Test converting state to dictionary"""
        state = SharedState()
        state.set_job_info("JD", "Resume")
        
        data = state.to_dict()
        
        assert isinstance(data, dict)
        assert data["job_description"] == "JD"
        assert data["resume_text"] == "Resume"
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_to_json(self):
        """Test converting state to JSON string"""
        state = SharedState()
        state.set_job_info("JD", "Resume")
        
        json_str = state.to_json()
        
        # Should be valid JSON
        data = json.loads(json_str)
        assert data["job_description"] == "JD"
        assert data["resume_text"] == "Resume"
    
    def test_from_dict(self):
        """Test creating state from dictionary"""
        data = {
            "job_description": "Test JD",
            "resume_text": "Test Resume",
            "skill_results": {
                "matched_skills": ["Python"],
                "missing_skills": ["Java"],
                "skill_match_score": 0.5
            }
        }
        
        state = SharedState.from_dict(data)
        
        assert state.job_description == "Test JD"
        assert state.resume_text == "Test Resume"
        assert state.skill_results is not None
        assert state.skill_results.skill_match_score == 0.5
    
    def test_reset(self):
        """Test resetting state"""
        state = SharedState()
        state.set_job_info("JD", "Resume")
        state.set_skill_results(SkillMatchingResult(
            matched_skills=[],
            missing_skills=[],
            skill_match_score=0.5
        ))
        
        state.reset()
        
        assert state.job_description == ""
        assert state.resume_text == ""
        assert state.skill_results is None


class TestSharedStateManager:
    """Test cases for SharedStateManager"""
    
    def setup_method(self):
        """Reset state manager before each test"""
        reset_state_manager()
    
    def teardown_method(self):
        """Cleanup after each test"""
        reset_state_manager()
    
    def test_create_state(self):
        """Test creating a state through manager"""
        manager = get_state_manager()
        state = manager.create_state()
        
        assert state.request_id is not None
        assert state.request_id.startswith("req_")
    
    def test_get_state(self):
        """Test getting a state by ID"""
        manager = get_state_manager()
        created = manager.create_state()
        
        retrieved = manager.get_state(created.request_id)
        
        assert retrieved is not None
        assert retrieved.request_id == created.request_id
    
    def test_get_nonexistent_state(self):
        """Test getting a state that doesn't exist"""
        manager = get_state_manager()
        
        state = manager.get_state("nonexistent")
        
        assert state is None
    
    def test_delete_state(self):
        """Test deleting a state"""
        manager = get_state_manager()
        state = manager.create_state()
        
        result = manager.delete_state(state.request_id)
        assert result is True
        
        # Should no longer exist
        assert manager.get_state(state.request_id) is None
    
    def test_delete_nonexistent_state(self):
        """Test deleting a state that doesn't exist"""
        manager = get_state_manager()
        
        result = manager.delete_state("nonexistent")
        assert result is False
    
    def test_list_states(self):
        """Test listing all active states"""
        manager = get_state_manager()
        
        state1 = manager.create_state()
        state2 = manager.create_state()
        
        states = manager.list_states()
        
        assert len(states) == 2
        assert state1.request_id in states
        assert state2.request_id in states
    
    def test_clear_all(self):
        """Test clearing all states"""
        manager = get_state_manager()
        
        manager.create_state()
        manager.create_state()
        
        assert len(manager.list_states()) == 2
        
        manager.clear_all()
        
        assert len(manager.list_states()) == 0
    
    def test_singleton_pattern(self):
        """Test that get_state_manager returns singleton"""
        manager1 = get_state_manager()
        manager2 = get_state_manager()
        
        assert manager1 is manager2

