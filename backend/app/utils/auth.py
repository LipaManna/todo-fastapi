"""
Authentication utilities for password hashing and verification.
"""
import hashlib
import bcrypt


def hash_password(password: str) -> str:
    """
    Hash password using bcrypt.
    Pre-hashes with SHA256 if password exceeds bcrypt's 72-byte limit.
    """
    # Ensure password is a string
    if not isinstance(password, str):
        password = str(password)

    # Encode to bytes to check length
    password_bytes = password.encode("utf-8")

    # If password is longer than 72 bytes, pre-hash with SHA256
    if len(password_bytes) > 72:
        # Pre-hash with SHA256 to get a fixed 64-character hex string
        pre_hashed = hashlib.sha256(password_bytes).hexdigest()
        # Encode the hex string to bytes for bcrypt
        password_to_hash = pre_hashed.encode("utf-8")
    else:
        # Password is short enough, use as-is
        password_to_hash = password_bytes

    # Use bcrypt directly to hash
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_to_hash, salt)
    # Return as string (bcrypt hash is already a string when decoded)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against hash.
    Pre-hashes with SHA256 if needed to match the hashing process.
    """
    # Ensure password is a string
    if not isinstance(plain_password, str):
        plain_password = str(plain_password)

    # Encode to bytes
    password_bytes = plain_password.encode("utf-8")

    # If password is longer than 72 bytes, pre-hash with SHA256
    if len(password_bytes) > 72:
        pre_hashed = hashlib.sha256(password_bytes).hexdigest()
        password_to_verify = pre_hashed.encode("utf-8")
    else:
        password_to_verify = password_bytes

    # Verify using bcrypt directly
    return bcrypt.checkpw(password_to_verify, hashed_password.encode("utf-8"))
