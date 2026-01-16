"""
User API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
    COOKIE_SECURE,
    COOKIE_HTTPONLY,
    COOKIE_SAMESITE,
)
from app.schemas.user import (
    UserRequest,
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    UserResponse,
)
from app.services import user_service
from app.utils.jwt import create_access_token, create_refresh_token

router = APIRouter(tags=["users"])


@router.get("/users")
def handle_get_users(db: Session = Depends(get_db)):
    """Get all users."""
    users = user_service.get_all_users(db)
    return {"data": users}


@router.post("/user")
def handle_create_user(payload: UserRequest, db: Session = Depends(get_db)):
    """Create a new user."""
    user_data = user_service.create_user(
        db, payload.name, payload.email, payload.password
    )
    return {"msg": "User created successfully", "data": user_data}


@router.post("/auth/register")
def handle_register_user(payload: UserRequest, db: Session = Depends(get_db)):
    """Register a new user (alias for create_user)."""
    return handle_create_user(payload, db)


@router.post("/auth/login", response_model=TokenResponse)
def handle_login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Authenticate user and return both access and refresh tokens with user data.
    
    Tokens are stored in httpOnly cookies for security (prevents XSS attacks).
    - Access token: Short-lived (30 minutes), use for API requests
    - Refresh token: Long-lived (7 days), use to get new access tokens
    """
    # Authenticate user
    user_data = user_service.authenticate_user(db, payload.email, payload.password)
    
    # Create access token (short-lived, contains user info)
    access_token_data = {
        "sub": str(user_data["id"]),  # User ID as string
        "email": user_data["email"],
        "name": user_data["name"]
    }
    access_token = create_access_token(data=access_token_data)
    
    # Create refresh token (long-lived, only contains user ID)
    refresh_token_data = {
        "sub": str(user_data["id"]),  # Only user ID for refresh token
    }
    refresh_token = create_refresh_token(data=refresh_token_data)
    
    # Set httpOnly cookies (secure, not accessible via JavaScript)
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # 30 minutes in seconds
        httponly=COOKIE_HTTPONLY,
        secure=COOKIE_SECURE,  # True in production (HTTPS only)
        samesite=COOKIE_SAMESITE,  # CSRF protection
        path="/",
    )
    
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,  # 7 days in seconds
        httponly=COOKIE_HTTPONLY,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path="/",
    )
    
    # Return user data (tokens are in cookies, not in response body for security)
    return TokenResponse(
        access_token=access_token,  # Still return for backward compatibility
        refresh_token=refresh_token,  # Still return for backward compatibility
        token_type="bearer",
        user=UserResponse(
            id=user_data["id"],
            name=user_data["name"],
            email=user_data["email"]
        )
    )


@router.post("/auth/refresh", response_model=RefreshTokenResponse)
def handle_refresh_token(
    request: Request,
    response: Response,
    payload: RefreshTokenRequest = None,
    db: Session = Depends(get_db),
):
    """
    Refresh access token using a valid refresh token.
    
    Accepts refresh token from:
    1. Cookie (preferred, more secure)
    2. Request body (for backward compatibility)
    
    Returns a new access token without requiring user credentials.
    The refresh token must be valid and not expired.
    """
    from app.utils.jwt import get_user_id_from_token
    
    # Get refresh token from cookie (preferred) or request body
    refresh_token = request.cookies.get("refresh_token")
    
    if not refresh_token and payload:
        refresh_token = payload.refresh_token
    
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token required")
    
    # Verify refresh token and get user ID
    user_id = get_user_id_from_token(refresh_token, token_type="refresh")
    
    # Get user from database
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = dict(user._mapping)
    
    # Create new access token
    access_token_data = {
        "sub": str(user_data["id"]),
        "email": user_data["email"],
        "name": user_data["name"]
    }
    access_token = create_access_token(data=access_token_data)
    
    # Update access token cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=COOKIE_HTTPONLY,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path="/",
    )
    
    return RefreshTokenResponse(
        access_token=access_token,
        token_type="bearer"
    )


@router.post("/auth/logout")
def handle_logout(response: Response):
    """
    Logout user by clearing authentication cookies.
    """
    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=COOKIE_HTTPONLY,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
    )
    response.delete_cookie(
        key="refresh_token",
        path="/",
        httponly=COOKIE_HTTPONLY,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
    )
    return {"msg": "Logged out successfully"}


@router.get("/auth/me", response_model=UserResponse)
def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Get current authenticated user information.
    Requires valid JWT token in Authorization header.
    
    Example request:
        GET /user/me
        Headers: Authorization: Bearer <token>
    """
    return UserResponse(
        id=current_user["id"],
        name=current_user["name"],
        email=current_user["email"]
    )


@router.put("/auth/user/{user_id}")
def handle_update_user(
    user_id: int, payload: UserRequest, db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing user.
    Requires authentication. Users can only update their own profile.
    """
    # Check if user is updating their own profile
    if current_user["id"] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")
    
    user_data = user_service.update_user(
        db, user_id, payload.name, payload.email, payload.password
    )
    # Remove password from response
    user_data.pop("password", None)
    return {"msg": "user updated", "data": user_data}


@router.delete("/auth/user/{user_id}")
def handle_delete_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Delete a user.
    Requires authentication. Users can only delete their own account.
    """
    # Check if user is deleting their own account
    if current_user["id"] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this user")
    
    user_service.delete_user(db, user_id)
    return {"msg": "user deleted"}
