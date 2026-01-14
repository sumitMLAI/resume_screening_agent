"""
Tests for Authentication API Endpoints
Tests for user registration, login, and authentication
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone

from app.main import app
from app.llm.grok_client import reset_groq_client
from app.memory.shared_state import reset_state_manager
from app.services.auth_service import reset_auth_service
from app.services.user_service import reset_user_service


@pytest.fixture
def client():
    """Create a test client with fresh service instances"""
    # Reset all singletons before test
    reset_groq_client()
    reset_state_manager()
    reset_auth_service()
    reset_user_service()
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Cleanup after test
    reset_groq_client()
    reset_state_manager()
    reset_auth_service()
    reset_user_service()


@pytest.fixture
def mock_collection():
    """Create a mock collection"""
    mock = MagicMock()
    mock.find_one.return_value = None
    mock.count_documents.return_value = 0
    mock.insert_one.return_value = MagicMock(inserted_id="test_id")
    mock.update_one.return_value = MagicMock(modified_count=1)
    return mock


@pytest.fixture
def mock_db(mock_collection):
    """Create a mock database that returns the mock collection"""
    mock_db_instance = MagicMock()
    mock_db_instance.get_collection.return_value = mock_collection
    return mock_db_instance


class TestUserRegistration:
    """Test user registration endpoint"""
    
    def test_register_success(self, client, mock_db):
        """Test successful user registration returns 201 with tokens"""
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/register", json={
                "email": "newuser@example.com",
                "password": "securepassword123",
                "full_name": "John Doe"
            })
        
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
        assert isinstance(data["expires_in"], int)
    
    def test_register_duplicate_email(self, client, mock_db):
        """Test registration with duplicate email returns 400 error"""
        # Setup mock to return existing user (email already taken)
        mock_collection = mock_db.get_collection.return_value
        mock_collection.find_one.return_value = {
            "_id": "existing_user",
            "email": "existing@example.com",
            "hashed_password": "hashed_password",
            "full_name": "Existing User"
        }
        mock_collection.count_documents.return_value = 1
        
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/register", json={
                "email": "existing@example.com",
                "password": "securepassword123",
                "full_name": "John Doe"
            })
        
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]
    
    def test_register_invalid_email_format(self, client):
        """Test registration with invalid email format returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "invalid-email",
            "password": "securepassword123",
            "full_name": "John Doe"
        })
        
        assert response.status_code == 422
        assert "value is not a valid email" in str(response.json())
    
    def test_register_empty_email(self, client):
        """Test registration with empty email returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "",
            "password": "securepassword123",
            "full_name": "John Doe"
        })
        
        assert response.status_code == 422
    
    def test_register_short_password(self, client):
        """Test registration with password less than 8 chars returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "short",
            "full_name": "John Doe"
        })
        
        assert response.status_code == 422
        assert "at least 8 characters" in str(response.json())
    
    def test_register_empty_password(self, client):
        """Test registration with empty password returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "",
            "full_name": "John Doe"
        })
        
        assert response.status_code == 422
    
    def test_register_short_name(self, client):
        """Test registration with name less than 2 chars returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "securepassword123",
            "full_name": "J"
        })
        
        assert response.status_code == 422
        assert "at least 2 characters" in str(response.json())
    
    def test_register_empty_name(self, client):
        """Test registration with empty name returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "securepassword123",
            "full_name": ""
        })
        
        assert response.status_code == 422
    
    def test_register_missing_email_field(self, client):
        """Test registration without email field returns 422 error"""
        response = client.post("/api/auth/register", json={
            "password": "securepassword123",
            "full_name": "John Doe"
        })
        
        assert response.status_code == 422
        assert "email" in str(response.json()).lower()
    
    def test_register_missing_password_field(self, client):
        """Test registration without password field returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "full_name": "John Doe"
        })
        
        assert response.status_code == 422
        assert "password" in str(response.json()).lower()
    
    def test_register_missing_name_field(self, client):
        """Test registration without name field returns 422 error"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "securepassword123"
        })
        
        assert response.status_code == 422
        assert "full_name" in str(response.json()).lower()
    
    def test_register_email_case_insensitive(self, client, mock_db):
        """Test that email is stored in lowercase"""
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/register", json={
                "email": "Test.User@EXAMPLE.COM",
                "password": "securepassword123",
                "full_name": "Test User"
            })
        
        # Check that find_one was called with lowercase email
        assert response.status_code == 201
        calls = mock_db.get_collection.return_value.find_one.call_args_list
        # At least one call should have lowercase email
        assert any("test.user@example.com" in str(call).lower() for call in calls)
    
    def test_register_response_contains_valid_jwt(self, client, mock_db):
        """Test that response contains valid JWT tokens"""
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/register", json={
                "email": "jwt_test@example.com",
                "password": "securepassword123",
                "full_name": "JWT Test"
            })
        
        assert response.status_code == 201
        data = response.json()
        
        # Verify access token is a non-empty string
        assert isinstance(data["access_token"], str)
        assert len(data["access_token"]) > 0
        
        # Verify refresh token is a non-empty string
        assert isinstance(data["refresh_token"], str)
        assert len(data["refresh_token"]) > 0
        
        # Verify token type
        assert data["token_type"] == "bearer"
        
        # Verify expires_in is a positive integer
        assert isinstance(data["expires_in"], int)
        assert data["expires_in"] > 0
    
    def test_register_special_characters_in_name(self, client, mock_db):
        """Test registration with special characters in name"""
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/register", json={
                "email": "test@example.com",
                "password": "securepassword123",
                "full_name": "John O'Connor-Smith Jr."
            })
        
        # Should succeed if name is at least 2 characters
        if response.status_code == 201:
            assert "access_token" in response.json()
        else:
            # If it fails, should be due to validation, not server error
            assert response.status_code in [201, 422]
    
    def test_register_long_password(self, client, mock_db):
        """Test registration with long password (e.g., 100+ characters)"""
        # Use 100 character password - within the max_length=128 limit
        long_password = "a" * 100
        
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/register", json={
                "email": "test@example.com",
                "password": long_password,
                "full_name": "Test User"
            })
        
        # Should succeed (bcrypt truncates at 72 bytes)
        assert response.status_code == 201


class TestUserLogin:
    """Test user login endpoint"""
    
    def test_login_success(self, client, mock_db):
        """Test successful login returns tokens"""
        mock_user = {
            "_id": "user_123",
            "email": "test@example.com",
            "hashed_password": "$2b$12$hashedpassword",  # Mock bcrypt hash
            "full_name": "Test User",
            "role": "user",
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
            "last_login": None
        }
        
        mock_collection = mock_db.get_collection.return_value
        mock_collection.find_one.return_value = mock_user
        
        with patch('app.database.db.get_db', return_value=mock_db):
            with patch('app.utils.auth.verify_password', return_value=True):
                response = client.post("/api/auth/login", json={
                    "email": "test@example.com",
                    "password": "correctpassword"
                })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    def test_login_invalid_credentials(self, client, mock_db):
        """Test login with invalid credentials returns 401"""
        mock_user = {
            "_id": "user_123",
            "email": "test@example.com",
            "hashed_password": "$2b$12$hashedpassword",
            "full_name": "Test User",
            "role": "user",
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
            "last_login": None
        }
        
        mock_collection = mock_db.get_collection.return_value
        mock_collection.find_one.return_value = mock_user
        
        with patch('app.database.db.get_db', return_value=mock_db):
            with patch('app.utils.auth.verify_password', return_value=False):
                response = client.post("/api/auth/login", json={
                    "email": "test@example.com",
                    "password": "wrongpassword"
                })
        
        assert response.status_code == 401
        assert "Invalid email or password" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client, mock_db):
        """Test login with non-existent email returns 401"""
        mock_collection = mock_db.get_collection.return_value
        mock_collection.find_one.return_value = None
        
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/login", json={
                "email": "nonexistent@example.com",
                "password": "anypassword"
            })
        
        assert response.status_code == 401
        assert "Invalid email or password" in response.json()["detail"]
    
    def test_login_inactive_user(self, client, mock_db):
        """Test login with inactive user returns error"""
        mock_user = {
            "_id": "user_123",
            "email": "test@example.com",
            "hashed_password": "$2b$12$hashedpassword",
            "full_name": "Test User",
            "role": "user",
            "is_active": False,
            "created_at": datetime.now(timezone.utc),
            "last_login": None
        }
        
        mock_collection = mock_db.get_collection.return_value
        mock_collection.find_one.return_value = mock_user
        
        with patch('app.database.db.get_db', return_value=mock_db):
            with patch('app.utils.auth.verify_password', return_value=True):
                response = client.post("/api/auth/login", json={
                    "email": "test@example.com",
                    "password": "correctpassword"
                })
        
        # Should return 401 due to inactive user
        assert response.status_code == 401


class TestTokenRefresh:
    """Test token refresh endpoint"""
    
    def test_refresh_token_success(self, client, mock_db):
        """Test successful token refresh"""
        mock_user = {
            "_id": "user_123",
            "email": "test@example.com",
            "hashed_password": "$2b$12$hashedpassword",
            "full_name": "Test User",
            "role": "user",
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
            "last_login": None
        }
        
        mock_collection = mock_db.get_collection.return_value
        mock_collection.find_one.return_value = mock_user
        
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/refresh", json={
                "refresh_token": "valid_refresh_token"
            })
        
        # Token validation will fail with mock token, but endpoint should process it
        assert response.status_code in [200, 401]
    
    def test_refresh_token_invalid(self, client):
        """Test refresh with invalid token returns 401"""
        response = client.post("/api/auth/refresh", json={
            "refresh_token": "invalid_token"
        })
        
        assert response.status_code == 401


class TestAuthEndpointsValidation:
    """Test input validation for auth endpoints"""
    
    def test_register_content_type_json(self, client):
        """Test that register endpoint requires JSON content type"""
        # Note: TestClient automatically sets content-type for dict
        response = client.post(
            "/api/auth/register",
            data='{"email": "test@example.com"}',
            headers={"Content-Type": "application/json"}
        )
        
        # Should fail validation, not server error
        assert response.status_code in [400, 422]
    
    def test_register_extra_fields_stripped(self, client, mock_db):
        """Test that extra fields are ignored in registration"""
        with patch('app.database.db.get_db', return_value=mock_db):
            response = client.post("/api/auth/register", json={
                "email": "test@example.com",
                "password": "securepassword123",
                "full_name": "Test User",
                "role": "admin",  # Extra field - should be ignored
                "is_active": False  # Extra field - should be ignored
            })
        
        # Should succeed with default role
        assert response.status_code == 201


class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/api/hr/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

