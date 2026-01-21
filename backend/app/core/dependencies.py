"""
Dependencies for FastAPI routes (authentication, authorization, etc.).
"""
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.utils.jwt import get_user_id_from_token
from app.services import user_service

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login", auto_error=False)


def get_token_from_cookie_or_header(request: Request, token: str = None) -> str:
    """
    Get access token from cookie (preferred) or Authorization header (fallback).
    """
    # If token is provided from OAuth2 scheme (for Swagger), use it
    if token:
        return token
    
    # Try cookie first (more secure, httpOnly)
    token = request.cookies.get("access_token")
    
    # Fallback to Authorization header
    if not token:
        authorization = request.headers.get("Authorization")
        if authorization and authorization.startswith("Bearer "):
            token = authorization.split("Bearer ")[1]
    
    return token


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Dependency to get the current authenticated user from JWT token.
    
    Token is retrieved from:
    1. OAuth2 Bearer token (for Swagger UI)
    2. httpOnly cookie (preferred, more secure)
    3. Authorization header (fallback for backward compatibility)
    
    Usage:
        @router.get("/protected")
        def protected_route(current_user = Depends(get_current_user)):
            return {"user_id": current_user["id"]}
    """
    # Get token from OAuth2 scheme, cookie, or header
    auth_token = get_token_from_cookie_or_header(request, token)
    
    if not auth_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify token and get user ID
    user_id = get_user_id_from_token(auth_token, token_type="access")
    
    # Get user from database
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_data = dict(user._mapping)
    user_data.pop("password", None)  # Remove password for security
    return user_data
