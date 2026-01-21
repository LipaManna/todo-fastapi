# Todo Database Setup

## Database Schema

You need to create a `todos` table in your database. Here's the SQL schema:

### PostgreSQL

```sql
-- Step 1: Create todo_status enum type (if it doesn't exist)
DO $$ BEGIN
    CREATE TYPE todo_status AS ENUM(
        'Pending',
        'In-progress',
        'Completed'
    );
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Step 2: Drop table if exists (for clean setup)
DROP TABLE IF EXISTS todos CASCADE;

-- Step 3: Create todos table with user_id column
CREATE TABLE todos (
    id SERIAL NOT NULL PRIMARY KEY,
    user_id INTEGER NOT NULL,  -- Must be defined BEFORE the FOREIGN KEY constraint
    title VARCHAR(100) NOT NULL,
    description TEXT,
    status todo_status NOT NULL DEFAULT 'Pending',
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ,
    CONSTRAINT fk_todos_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Step 4: Create indexes for faster queries
CREATE INDEX idx_todos_user_id ON todos(user_id);
CREATE INDEX idx_todos_status ON todos(status);
CREATE INDEX idx_todos_created_at ON todos(created_at DESC);
```

**Alternative: If you already have a `todos` table without `user_id`:**

```sql
-- Add user_id column to existing table
ALTER TABLE todos
ADD COLUMN user_id INTEGER;

-- Update existing rows (set to a valid user_id or handle as needed)
-- UPDATE todos SET user_id = 1;  -- Replace 1 with actual user_id

-- Make user_id NOT NULL after updating existing rows
ALTER TABLE todos
ALTER COLUMN user_id SET NOT NULL;

-- Add foreign key constraint
ALTER TABLE todos
ADD CONSTRAINT fk_todos_user_id 
FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
```

### If you need to add the enum type later:

```sql
-- Check if enum exists, if not create it
DO $$ BEGIN
    CREATE TYPE todo_status AS ENUM(
        'Pending',
        'In-progress',
        'Completed'
    );
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;
```

## API Endpoints

### Get All Todos
```
GET /todos
Headers: Authorization: Bearer <token> (or cookies)
Response: List of todos for the authenticated user
```

### Create Todo
```
POST /todos
Headers: Authorization: Bearer <token> (or cookies)
Body: {
  "title": "My Todo",
  "description": "Optional description",
  "status": "Pending"  // Options: "Pending", "In-progress", "Completed"
}
Response: Created todo
```

### Get Todo by ID
```
GET /todos/{todo_id}
Headers: Authorization: Bearer <token> (or cookies)
Response: Todo details
```

### Update Todo
```
PUT /todos/{todo_id}
Headers: Authorization: Bearer <token> (or cookies)
Body: {
  "title": "Updated title",  // Optional
  "description": "Updated description",  // Optional
  "status": "In-progress"  // Optional: "Pending", "In-progress", "Completed"
}
Response: Updated todo
```

### Delete Todo
```
DELETE /todos/{todo_id}
Headers: Authorization: Bearer <token> (or cookies)
Response: { "msg": "Todo deleted successfully" }
```

## Status Values

The `status` field accepts one of three values:
- `"Pending"` - Default status for new todos
- `"In-progress"` - Todo is being worked on (note: hyphen, not space)
- `"Completed"` - Todo is finished

## Security Features

- ✅ **User Isolation**: Users can only access their own todos
- ✅ **Authentication Required**: All endpoints require valid JWT token
- ✅ **Authorization**: Todo operations are scoped to the authenticated user

## Example Usage

### Frontend (React)

```javascript
import api from './api';

// Get all todos
const todos = await api.get('/todos');

// Create todo
const newTodo = await api.post('/todos', {
  title: 'Buy groceries',
  description: 'Milk, eggs, bread',
  status: 'Pending'
});

// Update todo status
const updated = await api.put(`/todos/${todoId}`, {
  status: 'In-progress'
});

// Mark as completed
const completed = await api.put(`/todos/${todoId}`, {
  status: 'Completed'
});

// Delete todo
await api.delete(`/todos/${todoId}`);
```

## Notes

- The `user_id` field is required for security (user isolation)
- The `status` field uses an enum type for data integrity
- `created_at` is automatically set on creation
- `updated_at` is automatically updated when a todo is modified
- All timestamps use `TIMESTAMPTZ` (timezone-aware)
