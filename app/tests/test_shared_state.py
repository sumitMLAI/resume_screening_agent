"""
Tests for Shared State Management
"""

import sys
import os
import pytest
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.memory.shared_state import SharedState, SharedStateManager
from app.schemas.hr_request import (
    SkillMatchingResult,
    ExperienceScoringResult,
    ProjectRelevanceResult,
    BiasDetectionResult,
)


class TestSharedState:
    """Test cases for SharedState class"""
    
    def test_default_initialization(self):
        """Test default values on initialization"""
        state = SharedState()
        
        assert state.job_description == ""
        assert state.resume_text == ""
        assert state.skill_results is None
        assert state.experience_results is None
        assert state.project_results is None
        assert state.bias_results is None
        assert state.request_id is None
    
    def test_set_job_info(self):
        """Test setting job information"""
        state = SharedState()
        state.set_job_info("Job desc", "Resume text")
        
        assert state.job_description == "Job desc"
        assert state.resume_text == "Resume text"
        assert state.updated_at != state.created_at
    
    def test_set_skill_results(self):
        """Test setting skill matching results"""
        state = SharedState()
        result = SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=["AWS"],
            skill_match_score=0.75
        )
        state.set_skill_results(result)
        
        assert state.skill_results.matched_skills == ["Python"]
        assert state.skill_results.skill_match_score == 0.75
    
    def test_set_experience_results(self):
        """Test setting experience scoring results"""
        state = SharedState()
        result = ExperienceScoringResult(
            years_of_experience=5.0,
            domain_relevance="High",
            experience_score=0.8
        )
        state.set_experience_results(result)
        
        assert state.experience_results.years_of_experience == 5.0
        assert state.experience_results.experience_score == 0.8
    
    def test_set_project_results(self):
        """Test setting project relevance results"""
        state = SharedState()
        result = ProjectRelevanceResult(
            relevant_projects=[],
            project_score=0.7,
            impact_level="Medium"
        )
        state.set_project_results(result)
        
        assert state.project_results.project_score == 0.7
        assert state.project_results.impact_level == "Medium"
    
    def test_set_bias_results(self):
        """Test setting bias detection results"""
        state = SharedState()
        result = BiasDetectionResult(
            bias_detected=False,
            bias_notes=""
        )
        state.set_bias_results(result)
        
        assert state.bias_results.bias_detected is False
    
    def test_get_skill_results_dict(self):
        """Test getting skill results as dictionary"""
        state = SharedState()
        result = SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=["AWS"],
            skill_match_score=0.75
        )
        state.set_skill_results(result)
        
        data = state.get_skill_results_dict()
        
        assert data["matched_skills"] == ["Python"]
        assert data["skill_match_score"] == 0.75
    
    def test_get_skill_results_dict_when_none(self):
        """Test getting skill results when None"""
        state = SharedState()
        
        data = state.get_skill_results_dict()
        
        assert data is None
    
    def test_to_dict(self):
        """Test converting state to dictionary"""
        state = SharedState()
        state.set_job_info("Job", "Resume")
        
        data = state.to_dict()
        
        assert data["job_description"] == "Job"
        assert data["resume_text"] == "Resume"
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_to_json(self):
        """Test converting state to JSON string"""
        state = SharedState()
        state.set_job_info("Job", "Resume")
        
        json_str = state.to_json()
        
        data = json.loads(json_str)
        assert data["job_description"] == "Job"
    
    def test_from_dict(self):
        """Test creating state from dictionary"""
        data = {
            "job_description": "JD",
            "resume_text": "Resume",
            "skill_results": {
                "matched_skills": ["Python"],
                "missing_skills": ["AWS"],
                "skill_match_score": 0.75
            },
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00",
            "request_id": "req_123"
        }
        
        state = SharedState.from_dict(data)
        
        assert state.job_description == "JD"
        assert state.skill_results.matched_skills == ["Python"]
        assert state.request_id == "req_123"
    
    def test_reset(self):
        """Test resetting state"""
        state = SharedState()
        state.set_job_info("Job", "Resume")
        state.set_skill_results(SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=[],
            skill_match_score=0.5
        ))
        
        original_created_at = state.created_at
        state.reset()
        
        assert state.job_description == ""
        assert state.resume_text == ""
        assert state.skill_results is None
        assert state.created_at == original_created_at
    
    def test_is_complete_when_empty(self):
        """Test is_complete returns False when no results"""
        state = SharedState()
        
        assert state.is_complete() is False
    
    def test_is_complete_when_partial(self):
        """Test is_complete returns False with partial results"""
        state = SharedState()
        state.set_job_info("Job", "Resume")
        state.set_skill_results(SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=[],
            skill_match_score=0.5
        ))
        
        assert state.is_complete() is False
    
    def test_is_complete_when_all_results(self):
        """Test is_complete returns True when all results present"""
        state = SharedState()
        state.set_job_info("Job", "Resume")
        state.set_skill_results(SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=[],
            skill_match_score=0.5
        ))
        state.set_experience_results(ExperienceScoringResult(
            years_of_experience=3.0,
            domain_relevance="Medium",
            experience_score=0.6
        ))
        state.set_project_results(ProjectRelevanceResult(
            relevant_projects=[],
            project_score=0.7,
            impact_level="Medium"
        ))
        state.set_bias_results(BiasDetectionResult(
            bias_detected=False,
            bias_notes=""
        ))
        
        assert state.is_complete() is True
    
    def test_has_bias_when_none(self):
        """Test has_bias returns False when no bias results"""
        state = SharedState()
        
        assert state.has_bias() is False
    
    def test_has_bias_when_no_bias_detected(self):
        """Test has_bias returns False when bias not detected"""
        state = SharedState()
        state.set_bias_results(BiasDetectionResult(
            bias_detected=False,
            bias_notes=""
        ))
        
        assert state.has_bias() is False
    
    def test_has_bias_when_bias_detected(self):
        """Test has_bias returns True when bias detected"""
        state = SharedState()
        state.set_bias_results(BiasDetectionResult(
            bias_detected=True,
            bias_notes="Name-based bias"
        ))
        
        assert state.has_bias() is True
    
    def test_get_final_score_empty(self):
        """Test get_final_score returns 0.0 when incomplete"""
        state = SharedState()
        
        assert state.get_final_score() == 0.0
    
    def test_get_final_score_with_results(self):
        """Test get_final_score calculates weighted score correctly"""
        state = SharedState()
        state.set_job_info("Job", "Resume")
        state.set_skill_results(SkillMatchingResult(
            matched_skills=["Python"],
            missing_skills=[],
            skill_match_score=0.8  # 40% weight = 0.32
        ))
        state.set_experience_results(ExperienceScoringResult(
            years_of_experience=5.0,
            domain_relevance="High",
            experience_score=0.7  # 30% weight = 0.21
        ))
        state.set_project_results(ProjectRelevanceResult(
            relevant_projects=[],
            project_score=0.6,  # 30% weight = 0.18
            impact_level="Medium"
        ))
        state.set_bias_results(BiasDetectionResult(
            bias_detected=False,
            bias_notes=""
        ))
        
        score = state.get_final_score()
        
        # 0.4*0.8 + 0.3*0.7 + 0.3*0.6 = 0.32 + 0.21 + 0.18 = 0.71
        assert score == pytest.approx(0.71, abs=0.01)


class TestSharedStateManager:
    """Test cases for SharedStateManager class"""
    
    def test_create_state(self):
        """Test creating a new state"""
        manager = SharedStateManager()
        state = manager.create_state()
        
        assert state.request_id is not None
        assert state.request_id.startswith("req_")
    
    def test_create_state_with_custom_id(self):
        """Test creating state with custom request ID"""
        manager = SharedStateManager()
        state = manager.create_state(request_id="custom_123")
        
        assert state.request_id == "custom_123"
    
    def test_get_state(self):
        """Test retrieving state by ID"""
        manager = SharedStateManager()
        created = manager.create_state()
        
        retrieved = manager.get_state(created.request_id)
        
        assert retrieved is not None
        assert retrieved.request_id == created.request_id
    
    def test_get_nonexistent_state(self):
        """Test retrieving non-existent state returns None"""
        manager = SharedStateManager()
        
        state = manager.get_state("nonexistent_id")
        
        assert state is None
    
    def test_update_state(self):
        """Test updating existing state"""
        manager = SharedStateManager()
        state = manager.create_state()
        state.set_job_info("Job", "Resume")
        
        manager.update_state(state)
        retrieved = manager.get_state(state.request_id)
        
        assert retrieved.job_description == "Job"
    
    def test_delete_state(self):
        """Test deleting state by ID"""
        manager = SharedStateManager()
        state = manager.create_state()
        
        result = manager.delete_state(state.request_id)
        
        assert result is True
        assert manager.get_state(state.request_id) is None
    
    def test_delete_nonexistent_state(self):
        """Test deleting non-existent state returns False"""
        manager = SharedStateManager()
        
        result = manager.delete_state("nonexistent")
        
        assert result is False
    
    def test_list_states(self):
        """Test listing all active state IDs"""
        manager = SharedStateManager()
        state1 = manager.create_state()
        state2 = manager.create_state()
        
        states = manager.list_states()
        
        assert len(states) == 2
        assert state1.request_id in states
        assert state2.request_id in states
    
    def test_clear_all(self):
        """Test clearing all states"""
        manager = SharedStateManager()
        manager.create_state()
        manager.create_state()
        
        manager.clear_all()
        
        assert len(manager.list_states()) == 0
    
    def test_multiple_states_independent(self):
        """Test that multiple states are independent"""
        manager = SharedStateManager()
        state1 = manager.create_state()
        state2 = manager.create_state()
        
        state1.set_job_info("Job1", "Resume1")
        state2.set_job_info("Job2", "Resume2")
        
        assert state1.job_description == "Job1"
        assert state2.job_description == "Job2"

