"""
User service layer for business logic.
"""
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from app.utils.auth import hash_password, verify_password


def get_user_by_email(db: Session, email: str):
    """Get user by email."""
    query = text("SELECT * FROM users WHERE email = :email")
    result = db.execute(query, {"email": email})
    return result.fetchone()


def get_user_by_id(db: Session, user_id: int):
    """Get user by ID."""
    query = text("SELECT * FROM users WHERE id = :id")
    result = db.execute(query, {"id": user_id})
    return result.fetchone()


def get_user_name(db: Session, user_id: int):
    """Get user name by ID."""
    query = text("SELECT name FROM users WHERE id = :id")
    result = db.execute(query, {"id": user_id})
    user = result.fetchone()
    if not user:
        return {"name": "no user found"}
    return {"name": user._mapping["name"]}


def create_user(db: Session, name: str, email: str, password: str):
    """Create a new user."""
    try:
        # Check if user with email already exists
        existing_user = get_user_by_email(db, email)
        if existing_user:
            raise HTTPException(
                status_code=400, detail="User with this email already exists"
            )

        # Hash the password
        hashed_password = hash_password(password)

        # Insert new user
        query = text(
            """
            INSERT INTO users (name,email,password) 
            VALUES (:name,:email,:password)
            RETURNING id, name, email
            """
        )
        result = db.execute(
            query,
            {"name": name, "email": email, "password": hashed_password},
        )
        db.commit()

        # Get the created user
        new_user = result.fetchone()
        if new_user:
            return dict(new_user._mapping)
        else:
            raise HTTPException(status_code=500, detail="Failed to create user")

    except HTTPException:
        db.rollback()
        raise
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(
            status_code=400, detail=f"Database constraint violation: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")


def update_user(db: Session, user_id: int, name: str, email: str, password: str):
    """Update an existing user."""
    hashed_password = hash_password(password)
    query = text(
        """
        UPDATE users
        SET name = :name,
            email = :email,
            password = :password
        WHERE id = :id
        RETURNING id, name, email, password;
    """
    )
    result = db.execute(
        query,
        {
            "id": user_id,
            "name": name,
            "email": email,
            "password": hashed_password,
        },
    )
    updated_user = result.fetchone()
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    db.commit()
    return dict(updated_user._mapping)


def delete_user(db: Session, user_id: int):
    """Delete a user."""
    query = text(
        """
        DELETE FROM users
        WHERE id = :id
        RETURNING id;
    """
    )
    result = db.execute(query, {"id": user_id})
    deleted_user = result.fetchone()
    if not deleted_user:
        raise HTTPException(status_code=404, detail="User not found")
    db.commit()
    return {"id": deleted_user._mapping["id"]}


def get_all_users(db: Session):
    """Get all users."""
    query = text("SELECT * FROM users")
    result = db.execute(query)
    users = result.all()
    return [dict(user._mapping) for user in users]


def authenticate_user(db: Session, email: str, password: str):
    """
    Authenticate a user by email and password.
    Returns user data without password.
    """
    user = get_user_by_email(db, email)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Get the hashed password from database
    user_data = dict(user._mapping)
    hashed_password = user_data.get("password")

    # Verify the plain password against the hashed password
    if not verify_password(password, hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Remove password from response for security
    user_data.pop("password", None)
    return user_data
