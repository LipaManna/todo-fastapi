"""
Health check endpoint.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services import user_service

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(user_id: int = 1, db: Session = Depends(get_db)):
    """Health check endpoint."""
    user_name = user_service.get_user_name(db, user_id)
    return {"msg": user_name["name"]}
