"""
Tests for Groq API Client
"""

import sys
import os
import json
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.llm.grok_client import GroqClient, get_groq_client, reset_groq_client


class TestGroqClient:
    """Test cases for GroqClient class"""
    
    def test_client_initialization_mock_mode(self):
        """Test client initialization with mock mode enabled"""
        reset_groq_client()
        client = GroqClient(mock_mode=True)
        assert client.mock_mode is True
        assert client.api_key is None  # Should not require API key in mock mode
    
    def test_client_initialization_without_api_key_raises_error(self):
        """Test that client raises error without API key when not in mock mode"""
        reset_groq_client()
        with pytest.raises(RuntimeError, match="GROQ_API_KEY environment variable not set"):
            GroqClient(api_key=None, mock_mode=False)
    
    def test_get_mock_response_skill_matching(self):
        """Test mock response for skill matching prompts"""
        client = GroqClient(mock_mode=True)
        prompt = "Skill Matching: Analyze Python and FastAPI skills"
        response = client._get_mock_response(prompt)
        
        # Response should be valid JSON
        result = json.loads(response)
        assert "matched_skills" in result
        assert "missing_skills" in result
        assert "skill_match_score" in result
        assert result["matched_skills"] == ["Python", "FastAPI"]
    
    def test_get_mock_response_experience_scoring(self):
        """Test mock response for experience scoring prompts"""
        client = GroqClient(mock_mode=True)
        prompt = "Experience Scoring: Evaluate 5 years of experience"
        response = client._get_mock_response(prompt)
        
        result = json.loads(response)
        assert "years_of_experience" in result
        assert "domain_relevance" in result
        assert "experience_score" in result
        assert result["years_of_experience"] == 5.0
    
    def test_get_mock_response_project_relevance(self):
        """Test mock response for project relevance prompts"""
        client = GroqClient(mock_mode=True)
        prompt = "Project Relevance: Analyze E-commerce Platform project"
        response = client._get_mock_response(prompt)
        
        result = json.loads(response)
        assert "relevant_projects" in result
        assert "project_score" in result
        assert "impact_level" in result
        assert len(result["relevant_projects"]) > 0
    
    def test_get_mock_response_bias_detection(self):
        """Test mock response for bias detection prompts"""
        client = GroqClient(mock_mode=True)
        prompt = "Bias Detection: Check resume for bias indicators"
        response = client._get_mock_response(prompt)
        
        result = json.loads(response)
        assert "bias_detected" in result
        assert "bias_notes" in result
        assert result["bias_detected"] is False
    
    def test_get_mock_response_parent_agent(self):
        """Test mock response for parent/HR manager prompts"""
        client = GroqClient(mock_mode=True)
        prompt = "HR Manager: Aggregate results and make final decision"
        response = client._get_mock_response(prompt)
        
        result = json.loads(response)
        assert "final_score" in result
        assert "shortlist" in result
        assert "decision" in result
        assert "reasoning" in result
        assert result["shortlist"] is True
    
    def test_get_mock_response_default(self):
        """Test default mock response for unrecognized prompts"""
        client = GroqClient(mock_mode=True)
        prompt = "Some unrecognized prompt"
        response = client._get_mock_response(prompt)
        
        result = json.loads(response)
        assert result["result"] == "Mock response"
        assert "input_length" in result
    
    def test_call_llm_mock_mode(self):
        """Test LLM call in mock mode returns mock response"""
        client = GroqClient(mock_mode=True)
        response = client.call_llm("Test prompt")
        
        # Should return JSON string
        result = json.loads(response)
        assert "result" in result or "matched_skills" in result
    
    def test_call_llm_with_history_mock_mode(self):
        """Test LLM call with history in mock mode"""
        client = GroqClient(mock_mode=True)
        conversation_history = [
            {"role": "user", "content": "Previous message"},
            {"role": "assistant", "content": "Previous response"}
        ]
        response = client.call_llm_with_history("New prompt", conversation_history)
        
        result = json.loads(response)
        assert "result" in result or "matched_skills" in result
    
    def test_call_llm_with_system_prompt_mock_mode(self):
        """Test LLM call with system and user prompts in mock mode"""
        client = GroqClient(mock_mode=True)
        response = client.call_llm_with_system_prompt(
            "You are a helpful assistant",
            "User message"
        )
        
        result = json.loads(response)
        assert "result" in result or "matched_skills" in result
    
    def test_set_mock_mode(self):
        """Test enabling/disabling mock mode"""
        client = GroqClient(mock_mode=False)
        assert client.mock_mode is False
        
        client.set_mock_mode(True)
        assert client.mock_mode is True
        
        client.set_mock_mode(False)
        assert client.mock_mode is False
    
    def test_parse_json_response_plain_json(self):
        """Test parsing plain JSON response"""
        client = GroqClient(mock_mode=True)
        response = '{"key": "value", "number": 42}'
        result = client.parse_json_response(response)
        
        assert result == {"key": "value", "number": 42}
    
    def test_parse_json_response_with_json_code_block(self):
        """Test parsing JSON wrapped in ```json code block"""
        client = GroqClient(mock_mode=True)
        response = """```json
{
    "key": "value",
    "number": 42
}
```"""
        result = client.parse_json_response(response)
        
        assert result == {"key": "value", "number": 42}
    
    def test_parse_json_response_with_code_block(self):
        """Test parsing JSON wrapped in ``` code block"""
        client = GroqClient(mock_mode=True)
        response = """```
{
    "key": "value"
}
```"""
        result = client.parse_json_response(response)
        
        assert result == {"key": "value"}
    
    def test_parse_json_response_with_whitespace(self):
        """Test parsing JSON with extra whitespace"""
        client = GroqClient(mock_mode=True)
        response = "   {\"key\": \"value\"}   "
        result = client.parse_json_response(response)
        
        assert result == {"key": "value"}
    
    def test_get_groq_client_singleton(self):
        """Test that get_groq_client returns singleton instance"""
        reset_groq_client()
        client1 = get_groq_client(mock_mode=True)
        client2 = get_groq_client()
        
        assert client1 is client2
        assert client1.mock_mode is True
    
    def test_reset_groq_client(self):
        """Test that reset_groq_client clears the singleton"""
        reset_groq_client()
        client1 = get_groq_client(mock_mode=True)
        reset_groq_client()
        client2 = get_groq_client(mock_mode=True)
        
        # After reset, should be a new instance
        # (Note: this test checks that reset actually clears the singleton)
        assert client1 is not client2

