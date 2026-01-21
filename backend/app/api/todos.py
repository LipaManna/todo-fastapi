"""
Todo API routes.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.todo import TodoCreate, TodoUpdate, TodoResponse
from app.services import todo_service

router = APIRouter(prefix="/todos", tags=["todos"])


@router.get("", response_model=List[TodoResponse])
def handle_get_todos(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get all todos for the current authenticated user.
    """
    todos = todo_service.get_all_todos(db, current_user["id"])
    return todos


@router.post("", response_model=TodoResponse, status_code=201)
def handle_create_todo(
    payload: TodoCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new todo for the current authenticated user.
    """
    todo_data = todo_service.create_todo(
        db=db,
        user_id=current_user["id"],
        title=payload.title,
        description=payload.description,
        status=payload.status,
    )
    return todo_data


@router.get("/{todo_id}", response_model=TodoResponse)
def handle_get_todo(
    todo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get a specific todo by ID.
    Users can only access their own todos.
    """
    todo = todo_service.get_todo_by_id(db, todo_id, current_user["id"])
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return dict(todo._mapping)


@router.put("/{todo_id}", response_model=TodoResponse)
def handle_update_todo(
    todo_id: int,
    payload: TodoUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update an existing todo.
    Users can only update their own todos.
    """
    todo_data = todo_service.update_todo(
        db=db,
        todo_id=todo_id,
        user_id=current_user["id"],
        title=payload.title,
        description=payload.description,
        status=payload.status,
    )
    return todo_data


@router.delete("/{todo_id}")
def handle_delete_todo(
    todo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a todo.
    Users can only delete their own todos.
    """
    todo_service.delete_todo(db, todo_id, current_user["id"])
    return {"msg": "Todo deleted successfully"}
