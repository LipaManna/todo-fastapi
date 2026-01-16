"""
JWT token creation and verification utilities.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from fastapi import HTTPException, status

from app.core.config import (
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token (short-lived, for API requests).
    
    Args:
        data: Dictionary containing the data to encode in the token (e.g., {"sub": user_id, "email": email})
        expires_delta: Optional timedelta for token expiration. If not provided, uses default from config.
    
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    to_encode["type"] = "access"  # Mark as access token
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT refresh token (long-lived, for getting new access tokens).
    
    Args:
        data: Dictionary containing the data to encode in the token (typically just {"sub": user_id})
        expires_delta: Optional timedelta for token expiration. If not provided, uses default from config.
    
    Returns:
        Encoded JWT refresh token string
    """
    to_encode = data.copy()
    to_encode["type"] = "refresh"  # Mark as refresh token
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> dict:
    """
    Verify and decode a JWT token.
    
    Args:
        token: JWT token string to verify
        token_type: Type of token to verify ("access" or "refresh")
    
    Returns:
        Decoded token payload as dictionary
    
    Raises:
        HTTPException: If token is invalid, expired, or wrong type
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Verify token type matches
        if payload.get("type") != token_type:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token type. Expected {token_type}",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_user_id_from_token(token: str, token_type: str = "access") -> int:
    """
    Extract user ID from JWT token.
    
    Args:
        token: JWT token string
        token_type: Type of token ("access" or "refresh")
    
    Returns:
        User ID from token
    
    Raises:
        HTTPException: If token is invalid or user_id is missing
    """
    payload = verify_token(token, token_type)
    user_id: Optional[int] = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return int(user_id)
