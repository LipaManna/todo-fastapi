"""
Todo schemas for request/response validation.
"""
from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


# Todo status enum (matches database enum)
TodoStatus = Literal["Pending", "In-progress", "Completed"]


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: TodoStatus = "Pending"


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TodoStatus] = None


class TodoResponse(BaseModel):
    id: int
    user_id: int
    title: str
    description: Optional[str]
    status: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
