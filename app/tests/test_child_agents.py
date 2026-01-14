"""
Tests for Child Agents (Skill Matching, Experience Scoring, Project Relevance, Bias Detection)
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.agents.children.skill_matching_agent import SkillMatchingAgent, run_skill_matching
from app.agents.children.experience_scoring_agent import ExperienceScoringAgent
from app.agents.children.project_relevance_agent import ProjectRelevanceAgent
from app.agents.children.bias_detection_agent import BiasDetectionAgent
from app.memory.shared_state import SharedState


class TestSkillMatchingAgent:
    """Test cases for SkillMatchingAgent"""
    
    def test_analyze_with_mock_client(self, mock_groq_client, sample_state):
        """Test skill matching analysis with mock client"""
        agent = SkillMatchingAgent(groq_client=mock_groq_client)
        result = agent.analyze(sample_state)
        
        assert result is not None
        assert isinstance(result.matched_skills, list)
        assert isinstance(result.missing_skills, list)
        assert 0.0 <= result.skill_match_score <= 1.0
    
    def test_run_returns_dict(self, mock_groq_client, sample_state):
        """Test run method returns dictionary"""
        agent = SkillMatchingAgent(groq_client=mock_groq_client)
        result = agent.run(sample_state)
        
        assert isinstance(result, dict)
        assert "matched_skills" in result
        assert "skill_match_score" in result
    
    def test_run_skill_matching_convenience_function(self, mock_groq_client, sample_state):
        """Test convenience function for skill matching"""
        result = run_skill_matching(sample_state, mock_groq_client)
        
        assert isinstance(result, dict)
        assert "matched_skills" in result
    
    def test_analyze_empty_resume(self, mock_groq_client):
        """Test skill matching with empty resume"""
        state = SharedState()
        state.set_job_info("Python Developer", "")
        
        agent = SkillMatchingAgent(groq_client=mock_groq_client)
        result = agent.analyze(state)
        
        # Should still return a result (possibly with low score)
        assert result is not None
        assert isinstance(result.skill_match_score, float)
    
    def test_analyze_empty_job_description(self, mock_groq_client):
        """Test skill matching with empty job description"""
        state = SharedState()
        state.set_job_info("", "Python, FastAPI experience")
        
        agent = SkillMatchingAgent(groq_client=mock_groq_client)
        result = agent.analyze(state)
        
        assert result is not None


class TestExperienceScoringAgent:
    """Test cases for ExperienceScoringAgent"""
    
    def test_analyze_with_mock_client(self, mock_groq_client, sample_state):
        """Test experience scoring analysis with mock client"""
        agent = ExperienceScoringAgent(groq_client=mock_groq_client)
        result = agent.analyze(sample_state)
        
        assert result is not None
        assert isinstance(result.years_of_experience, float)
        assert isinstance(result.domain_relevance, str)
        assert 0.0 <= result.experience_score <= 1.0
    
    def test_analyze_senior_profile(self, mock_groq_client, strong_resume, sample_job_description):
        """Test experience scoring with senior profile"""
        state = SharedState()
        state.set_job_info(sample_job_description, strong_resume)
        
        agent = ExperienceScoringAgent(groq_client=mock_groq_client)
        result = agent.analyze(state)
        
        # Senior profile should have more years and higher score
        assert result.years_of_experience >= 5.0
        assert result.experience_score >= 0.7
    
    def test_analyze_junior_profile(self, mock_groq_client, weak_resume, sample_job_description):
        """Test experience scoring with junior profile"""
        state = SharedState()
        state.set_job_info(sample_job_description, weak_resume)
        
        agent = ExperienceScoringAgent(groq_client=mock_groq_client)
        result = agent.analyze(state)
        
        # Junior profile should have fewer years and lower score
        assert result.years_of_experience <= 3.0


class TestProjectRelevanceAgent:
    """Test cases for ProjectRelevanceAgent"""
    
    def test_analyze_with_mock_client(self, mock_groq_client, sample_state):
        """Test project relevance analysis with mock client"""
        agent = ProjectRelevanceAgent(groq_client=mock_groq_client)
        
        # Pass skill results for context
        skill_results = {"matched_skills": ["Python", "FastAPI"], "skill_match_score": 0.6}
        result = agent.analyze(sample_state, skill_results)
        
        assert result is not None
        assert isinstance(result.relevant_projects, list)
        assert 0.0 <= result.project_score <= 1.0
        assert result.impact_level in ["Low", "Medium", "High"]
    
    def test_analyze_with_skill_results(self, mock_groq_client, sample_state):
        """Test project relevance uses skill results for context"""
        agent = ProjectRelevanceAgent(groq_client=mock_groq_client)
        
        # Skill results showing partial skill match
        skill_results = {
            "matched_skills": ["Python"],
            "missing_skills": ["Kubernetes", "AWS"],
            "skill_match_score": 0.5
        }
        result = agent.analyze(sample_state, skill_results)
        
        assert result is not None
        assert result.project_score >= 0.0
    
    def test_project_score_fallback(self, mock_groq_client, sample_state):
        """Test that project score has fallback logic"""
        agent = ProjectRelevanceAgent(groq_client=mock_groq_client)
        
        # High skill match should lead to reasonable project score
        skill_results = {"matched_skills": ["Python", "FastAPI"], "skill_match_score": 0.8}
        result = agent.analyze(sample_state, skill_results)
        
        # With high skill match, project score should be at least 0.4
        assert result.project_score >= 0.4


class TestBiasDetectionAgent:
    """Test cases for BiasDetectionAgent"""
    
    def test_analyze_with_mock_client(self, mock_groq_client, sample_state):
        """Test bias detection analysis with mock client"""
        agent = BiasDetectionAgent(groq_client=mock_groq_client)
        result = agent.analyze(sample_state)
        
        assert result is not None
        assert isinstance(result.bias_detected, bool)
        assert isinstance(result.bias_notes, str)
    
    def test_bias_not_detected_in_standard_resume(self, mock_groq_client, sample_resume):
        """Test bias not detected in standard professional resume"""
        state = SharedState()
        state.set_job_info("Job desc", sample_resume)
        
        agent = BiasDetectionAgent(groq_client=mock_groq_client)
        result = agent.analyze(state)
        
        # Standard resume should not have bias
        assert result.bias_detected is False or len(result.bias_notes) == 0
    
    def test_run_returns_dict(self, mock_groq_client, sample_state):
        """Test run method returns dictionary"""
        agent = BiasDetectionAgent(groq_client=mock_groq_client)
        result = agent.run(sample_state)
        
        assert isinstance(result, dict)
        assert "bias_detected" in result
        assert "bias_notes" in result


class TestChildAgentsIntegration:
    """Integration tests for child agents"""
    
    def test_all_agents_produce_results(self, mock_groq_client, sample_state):
        """Test that all child agents can produce results"""
        skill_agent = SkillMatchingAgent(groq_client=mock_groq_client)
        experience_agent = ExperienceScoringAgent(groq_client=mock_groq_client)
        project_agent = ProjectRelevanceAgent(groq_client=mock_groq_client)
        bias_agent = BiasDetectionAgent(groq_client=mock_groq_client)
        
        skill_result = skill_agent.analyze(sample_state)
        experience_result = experience_agent.analyze(sample_state)
        
        skill_dict = skill_result.model_dump()
        project_result = project_agent.analyze(sample_state, skill_dict)
        bias_result = bias_agent.analyze(sample_state)
        
        # All results should be valid
        assert skill_result.skill_match_score >= 0.0
        assert experience_result.experience_score >= 0.0
        assert project_result.project_score >= 0.0
        assert isinstance(bias_result.bias_detected, bool)
    
    def test_agents_work_with_different_profiles(self, mock_groq_client, 
                                                   strong_resume, weak_resume,
                                                   sample_job_description):
        """Test agents work correctly with different resume profiles"""
        skill_agent = SkillMatchingAgent(groq_client=mock_groq_client)
        experience_agent = ExperienceScoringAgent(groq_client=mock_groq_client)
        
        # Test strong profile
        strong_state = SharedState()
        strong_state.set_job_info(sample_job_description, strong_resume)
        
        strong_skill = skill_agent.analyze(strong_state)
        strong_exp = experience_agent.analyze(strong_state)
        
        # Test weak profile
        weak_state = SharedState()
        weak_state.set_job_info(sample_job_description, weak_resume)
        
        weak_skill = skill_agent.analyze(weak_state)
        weak_exp = experience_agent.analyze(weak_state)
        
        # Strong profile should score higher or equal
        assert strong_skill.skill_match_score >= weak_skill.skill_match_score
        assert strong_exp.experience_score >= weak_exp.experience_score

