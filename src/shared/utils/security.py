

"""Security utilities for password hashing and JWT management."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any
import hashlib

from jose import JWTError, jwt
from passlib.context import CryptContext

from src.settings import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _pre_hash(password: str) -> bytes:
    """Normalize password to fixed length (removes bcrypt 72-byte limit)."""
    return hashlib.sha256(password.encode("utf-8")).digest()

def hash_password(password: str) -> str:
    """Hash a plain-text password."""
    return pwd_context.hash(_pre_hash(password))


"""def verify_password(plain_password: str, hashed_password: str) -> bool:
   # #Verify password using same pre-hash strategy.
    return pwd_context.verify(_pre_hash(plain_password), hashed_password)"""

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Try new method (pre-hashed)
    try:
        if pwd_context.verify(_pre_hash(plain_password), hashed_password):
            return True
    except Exception:
        pass

    # Fallback: old method (raw password)
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


def create_jwt_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """Create a signed JWT token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


class TokenExpiredError(Exception):
    """Raised when a JWT token has expired."""


class TokenInvalidError(Exception):
    """Raised when a JWT token is malformed or has an invalid signature."""


def decode_jwt_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT token.

    Raises:
        TokenExpiredError: if the token has expired.
        TokenInvalidError: if the token is malformed or signature is invalid.
    """
    from jose.exceptions import ExpiredSignatureError
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except ExpiredSignatureError:
        raise TokenExpiredError("Token has expired")
    except JWTError:
        raise TokenInvalidError("Invalid token")


def generate_opaque_token() -> str:
    """Generate a secure opaque string for refresh tokens."""
    return uuid.uuid4().hex


def hash_token(token: str) -> str:
    """Hash a token string using SHA256."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
