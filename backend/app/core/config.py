"""
Application configuration settings.
"""
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "secret_key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Short-lived access token
REFRESH_TOKEN_EXPIRE_DAYS = 7  # Long-lived refresh token (7 days)

# Cookie settings
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "False").lower() == "true"  # True in production (HTTPS)
COOKIE_HTTPONLY = True  # Prevents JavaScript access (XSS protection)
COOKIE_SAMESITE = "lax"  # CSRF protection: "strict", "lax", or "none"

# CORS origins
ORIGINS = [
    "http://localhost",
    "http://localhost:5173",
]
