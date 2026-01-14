"""
Authentication Utilities
Password hashing and JWT token management
"""

import sys
import os

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from datetime import datetime, timedelta, timezone
from typing import Optional
import hashlib
import secrets

from jose import JWTError, jwt
from passlib.context import CryptContext


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__default_rounds=12)


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    try:
        # Truncate password to 72 bytes max for bcrypt compatibility
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            password = password_bytes[:72].decode('utf-8', errors='ignore')
        
        return pwd_context.hash(password)
    except Exception as e:
        # Fallback to a simple hash if bcrypt fails
        import hashlib
        salt = secrets.token_hex(16)
        return f"fallback${salt}${hashlib.sha256((salt + password).encode()).hexdigest()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password to verify against
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        # Check if it's a fallback hash
        if hashed_password.startswith("fallback$"):
            parts = hashed_password.split("$")
            if len(parts) == 3:
                salt = parts[1]
                expected_hash = hashlib.sha256((salt + plain_password).encode()).hexdigest()
                return expected_hash == parts[2]
            return False
        
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


# JWT Configuration
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Data to encode in the token
        expires_delta: Token expiration time
        
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    
    secret_key = os.getenv("JWT_SECRET_KEY", "your-super-secret-key-change-in-production")
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)
    
    return encoded_jwt


def create_refresh_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT refresh token.
    
    Args:
        data: Data to encode in the token
        expires_delta: Token expiration time
        
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire, "type": "refresh"})
    
    secret_key = os.getenv("JWT_SECRET_KEY", "your-super-secret-key-change-in-production")
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)
    
    return encoded_jwt


def decode_token(token: str) -> dict:
    """
    Decode and verify a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded token payload
        
    Raises:
        JWTError: If token is invalid or expired
    """
    secret_key = os.getenv("JWT_SECRET_KEY", "your-super-secret-key-change-in-production")
    
    try:
        payload = jwt.decode(token, secret_key, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        raise JWTError(f"Invalid token: {str(e)}")


def get_token_expiration(token: str) -> Optional[datetime]:
    """
    Get the expiration time from a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Expiration datetime or None if invalid
    """
    try:
        payload = decode_token(token)
        exp_timestamp = payload.get("exp")
        if exp_timestamp:
            return datetime.utcfromtimestamp(exp_timestamp)
        return None
    except JWTError:
        return None


def create_password_reset_token(user_id: str) -> tuple[str, datetime]:
    """
    Create a password reset token.
    
    Args:
        user_id: User ID to create token for
        
    Returns:
        Tuple of (token, expiration datetime)
    """
    # Generate a secure random token
    token = secrets.token_urlsafe(32)
    
    # Set expiration to 1 hour from now
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
    
    # Create signed token
    to_encode = {
        "sub": user_id,
        "token": token,
        "exp": expires_at,
        "type": "password_reset"
    }
    
    secret_key = os.getenv("JWT_SECRET_KEY", "your-super-secret-key-change-in-production")
    signed_token = jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)
    
    return signed_token, expires_at


def verify_password_reset_token(token: str) -> Optional[str]:
    """
    Verify a password reset token and return user ID.
    
    Args:
        token: Password reset token
        
    Returns:
        User ID if valid, None otherwise
    """
    secret_key = os.getenv("JWT_SECRET_KEY", "your-super-secret-key-change-in-production")
    
    try:
        payload = jwt.decode(token, secret_key, algorithms=[ALGORITHM])
        
        if payload.get("type") != "password_reset":
            return None
        
        return payload.get("sub")
    except JWTError:
        return None


def hash_resume_text(resume_text: str) -> str:
    """
    Create a hash of resume text for storage and comparison.
    
    Args:
        resume_text: Resume text to hash
        
    Returns:
        SHA-256 hash of the resume text
    """
    return hashlib.sha256(resume_text.encode()).hexdigest()


def generate_user_id() -> str:
    """
    Generate a unique user ID.
    
    Returns:
        Unique user ID string
    """
    import uuid
    return f"user_{uuid.uuid4().hex[:12]}"


def generate_record_id() -> str:
    """
    Generate a unique record ID.
    
    Returns:
        Unique record ID string
    """
    import uuid
    return f"rec_{uuid.uuid4().hex[:12]}"

