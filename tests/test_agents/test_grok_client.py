"""
Tests for the Groq/LLM Client
"""

import pytest
from unittest.mock import patch, MagicMock
import json

from app.llm.grok_client import GroqClient, get_groq_client, reset_groq_client


class TestGroqClient:
    """Test cases for GroqClient"""
    
    def setup_method(self):
        """Reset client before each test"""
        reset_groq_client()
    
    def teardown_method(self):
        """Cleanup after each test"""
        reset_groq_client()
    
    def test_init_with_api_key(self):
        """Test client initialization with API key"""
        client = GroqClient(api_key="test_key")
        assert client.api_key == "test_key"
        assert client.mock_mode is False
    
    def test_init_with_env_var(self):
        """Test client initialization using environment variable"""
        with patch.dict("os.environ", {"GROQ_API_KEY": "env_key"}):
            client = GroqClient()
            assert client.api_key == "env_key"
    
    def test_init_without_api_key_raises_error(self):
        """Test that missing API key raises RuntimeError"""
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(RuntimeError, match="GROQ_API_KEY environment variable not set"):
                GroqClient()
    
    def test_init_mock_mode(self):
        """Test mock mode initialization"""
        client = GroqClient(api_key="test", mock_mode=True)
        assert client.mock_mode is True
    
    def test_parse_json_response(self):
        """Test JSON parsing from LLM response"""
        client = GroqClient(api_key="test", mock_mode=True)
        
        # Test basic JSON
        response = '{"key": "value", "number": 42}'
        result = client.parse_json_response(response)
        assert result == {"key": "value", "number": 42}
    
    def test_parse_json_response_with_code_blocks(self):
        """Test JSON parsing with code block markers"""
        client = GroqClient(api_key="test", mock_mode=True)
        
        # Test with json code block
        response = '```json\n{"key": "value"}\n```'
        result = client.parse_json_response(response)
        assert result == {"key": "value"}
        
        # Test with plain code block
        response = '```\n{"key": "value"}\n```'
        result = client.parse_json_response(response)
        assert result == {"key": "value"}
    
    def test_call_llm_mock_skill_matching(self):
        """Test mock LLM call for skill matching"""
        client = GroqClient(api_key="test", mock_mode=True)
        
        prompt = "You are a Skill Matching Agent..."
        response = client.call_llm(prompt)
        
        result = json.loads(response)
        assert "matched_skills" in result
        assert "missing_skills" in result
        assert "skill_match_score" in result
    
    def test_call_llm_mock_experience_scoring(self):
        """Test mock LLM call for experience scoring"""
        client = GroqClient(api_key="test", mock_mode=True)
        
        prompt = "You are an Experience Scoring Agent..."
        response = client.call_llm(prompt)
        
        result = json.loads(response)
        assert "years_of_experience" in result
        assert "domain_relevance" in result
        assert "experience_score" in result
    
    def test_call_llm_mock_bias_detection(self):
        """Test mock LLM call for bias detection"""
        client = GroqClient(api_key="test", mock_mode=True)
        
        prompt = "You are a Bias Detection Agent..."
        response = client.call_llm(prompt)
        
        result = json.loads(response)
        assert "bias_detected" in result
        assert "bias_notes" in result
    
    def test_call_llm_mock_parent_agent(self):
        """Test mock LLM call for parent agent"""
        client = GroqClient(api_key="test", mock_mode=True)
        
        prompt = "You are the HR Manager Agent..."
        response = client.call_llm(prompt)
        
        result = json.loads(response)
        assert "final_score" in result
        assert "shortlist" in result
        assert "decision" in result
        assert "reasoning" in result
    
    def test_get_groq_client_singleton(self):
        """Test get_groq_client returns singleton"""
        client1 = get_groq_client(mock_mode=True)
        client2 = get_groq_client()
        
        assert client1 is client2
        assert client1.mock_mode is True
    
    def test_reset_groq_client(self):
        """Test reset_groq_client clears singleton"""
        client1 = get_groq_client(mock_mode=True)
        reset_groq_client()
        client2 = get_groq_client(mock_mode=True)
        
        assert client1 is not client2
    
    @patch("app.llm.grok_client.requests.post")
    def test_call_llm_real_api(self, mock_post):
        """Test real API call with mocked requests"""
        # Setup mock response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [
                {"message": {"content": '{"result": "success"}'}}
            ]
        }
        mock_post.return_value = mock_response
        
        client = GroqClient(api_key="test_key")
        client.mock_mode = False  # Use real mode
        
        response = client.call_llm("test prompt")
        assert response == '{"result": "success"}'
        
        # Verify request was made
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        assert "json" in call_args.kwargs
        assert call_args.kwargs["json"]["model"] == "llama-3.3-70b-versatile"

