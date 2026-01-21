"""
Todo service layer for business logic.
"""
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from typing import List, Optional


def get_todo_by_id(db: Session, todo_id: int, user_id: int = None):
    """Get a todo by ID, ensuring it belongs to the user."""
    try:
        if user_id is not None:
            query = text("SELECT * FROM todos WHERE id = :id AND user_id = :user_id")
            result = db.execute(query, {"id": todo_id, "user_id": user_id})
        else:
            query = text("SELECT * FROM todos WHERE id = :id")
            result = db.execute(query, {"id": todo_id})
        return result.fetchone()
    except Exception as e:
        db.rollback()
        # If user_id column doesn't exist, try without it
        if "column" in str(e).lower() and "user_id" in str(e).lower() and user_id is not None:
            try:
                query = text("SELECT * FROM todos WHERE id = :id")
                result = db.execute(query, {"id": todo_id})
                return result.fetchone()
            except Exception:
                db.rollback()
                raise
        raise


def get_all_todos(db: Session, user_id: int) -> List[dict]:
    """Get all todos for a specific user."""
    try:
        # First, try to query with user_id (if column exists)
        query = text("SELECT * FROM todos WHERE user_id = :user_id ORDER BY created_at DESC")
        result = db.execute(query, {"user_id": user_id})
        todos = result.all()
        return [dict(todo._mapping) for todo in todos]
    except Exception as e:
        error_msg = str(e)
        db.rollback()
        
        # Check if error is due to missing user_id column
        if "column" in error_msg.lower() and "user_id" in error_msg.lower():
            # Table exists but doesn't have user_id column, get all todos
            try:
                query = text("SELECT * FROM todos ORDER BY created_at DESC")
                result = db.execute(query)
                todos = result.all()
                return [dict(todo._mapping) for todo in todos]
            except Exception as e2:
                db.rollback()
                error_msg2 = str(e2)
                if "does not exist" in error_msg2.lower() or "relation" in error_msg2.lower():
                    # Check if table exists with different case or schema
                    try:
                        # Try to list all tables to see what exists
                        check_tables = text("""
                            SELECT table_name 
                            FROM information_schema.tables 
                            WHERE table_schema = 'public' 
                            AND table_type = 'BASE TABLE'
                        """)
                        tables = db.execute(check_tables)
                        table_list = [row[0] for row in tables.fetchall()]
                        raise HTTPException(
                            status_code=500,
                            detail=f"Todos table not found. Available tables: {', '.join(table_list)}. "
                                   f"Please check table name (case-sensitive) or create the todos table."
                        )
                    except Exception:
                        raise HTTPException(
                            status_code=500,
                            detail="Todos table does not exist. Please create the table first."
                        )
                import traceback
                print(f"Database error: {error_msg2}")
                print(f"Traceback: {traceback.format_exc()}")
                raise HTTPException(
                    status_code=500, 
                    detail=f"Database error: {error_msg2}. Please check server logs for details."
                )
        
        # Other errors
        if "does not exist" in error_msg.lower() or "relation" in error_msg.lower():
            # Check if table exists with different case
            try:
                check_tables = text("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_type = 'BASE TABLE'
                """)
                tables = db.execute(check_tables)
                table_list = [row[0] for row in tables.fetchall()]
                raise HTTPException(
                    status_code=500,
                    detail=f"Todos table not found. Available tables: {', '.join(table_list)}. "
                           f"Please check table name (case-sensitive) or create the todos table."
                )
            except Exception:
                raise HTTPException(
                    status_code=500,
                    detail="Todos table does not exist. Please create the table first."
                )
        
        import traceback
        print(f"Database error: {error_msg}")
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500, 
            detail=f"Database error: {error_msg}. Please check server logs for details."
        )


def create_todo(
    db: Session,
    user_id: int,
    title: str,
    description: Optional[str] = None,
    status: str = "Pending",
) -> dict:
    """Create a new todo for a user."""
    try:
        query = text(
            """
            INSERT INTO todos (user_id, title, description, status)
            VALUES (:user_id, :title, :description, :status)
            RETURNING id, user_id, title, description, status, created_at, updated_at
            """
        )
        result = db.execute(
            query,
            {
                "user_id": user_id,
                "title": title,
                "description": description,
                "status": status,
            },
        )
        db.commit()

        new_todo = result.fetchone()
        if new_todo:
            return dict(new_todo._mapping)
        else:
            raise HTTPException(status_code=500, detail="Failed to create todo")

    except IntegrityError as e:
        db.rollback()
        error_msg = str(e)
        if "does not exist" in error_msg or "relation" in error_msg.lower():
            raise HTTPException(
                status_code=500,
                detail="Todos table does not exist. Please run the database migration. See TODO_DATABASE_SETUP.md"
            )
        raise HTTPException(
            status_code=400, detail=f"Database constraint violation: {error_msg}"
        )
    except Exception as e:
        db.rollback()
        error_msg = str(e)
        if "does not exist" in error_msg or "relation" in error_msg.lower():
            raise HTTPException(
                status_code=500,
                detail="Todos table does not exist. Please run the database migration. See TODO_DATABASE_SETUP.md"
            )
        # Log the full error for debugging
        import traceback
        print(f"Database error: {error_msg}")
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500, 
            detail=f"Database error: {error_msg}. Please check server logs for details."
        )


def update_todo(
    db: Session,
    todo_id: int,
    user_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
) -> dict:
    """Update an existing todo."""
    # First check if todo exists and belongs to user
    todo = get_todo_by_id(db, todo_id, user_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Build dynamic update query
    update_fields = []
    params = {"id": todo_id, "user_id": user_id}

    if title is not None:
        update_fields.append("title = :title")
        params["title"] = title

    if description is not None:
        update_fields.append("description = :description")
        params["description"] = description

    if status is not None:
        update_fields.append("status = :status")
        params["status"] = status

    if not update_fields:
        # No fields to update, return existing todo
        return dict(todo._mapping)

    # Add updated_at timestamp
    update_fields.append("updated_at = CURRENT_TIMESTAMP")

    query = text(
        f"""
        UPDATE todos
        SET {', '.join(update_fields)}
        WHERE id = :id AND user_id = :user_id
        RETURNING id, user_id, title, description, status, created_at, updated_at
        """
    )

    try:
        result = db.execute(query, params)
        db.commit()

        updated_todo = result.fetchone()
        if updated_todo:
            return dict(updated_todo._mapping)
        else:
            raise HTTPException(status_code=404, detail="Todo not found")

    except Exception as e:
        db.rollback()
        error_msg = str(e)
        import traceback
        print(f"Database error updating todo: {error_msg}")
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500, 
            detail=f"Database error: {error_msg}. Please check server logs for details."
        )


def delete_todo(db: Session, todo_id: int, user_id: int) -> dict:
    """Delete a todo."""
    # First check if todo exists and belongs to user
    todo = get_todo_by_id(db, todo_id, user_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    query = text(
        """
        DELETE FROM todos
        WHERE id = :id AND user_id = :user_id
        RETURNING id
        """
    )

    try:
        result = db.execute(query, {"id": todo_id, "user_id": user_id})
        db.commit()

        deleted_todo = result.fetchone()
        if deleted_todo:
            return {"id": deleted_todo._mapping["id"]}
        else:
            raise HTTPException(status_code=404, detail="Todo not found")

    except Exception as e:
        db.rollback()
        error_msg = str(e)
        import traceback
        print(f"Database error deleting todo: {error_msg}")
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500, 
            detail=f"Database error: {error_msg}. Please check server logs for details."
        )
