# How to Use Redux Todo Slice with Backend API

## Setup Complete ✅

1. **Redux Store** - Created at `src/store/store.js`
2. **Todo Service** - API functions at `src/api/services/todoService.js`
3. **Todo Slice** - Redux slice with async thunks at `src/slices/ToDo.js`
4. **React-Redux** - Installed and configured

## Available Actions

### Async Thunks (API calls):
- `fetchTodos()` - Fetch all todos from backend
- `addTodo(todoData)` - Create new todo
- `editTodo({ id, ...todoData })` - Update todo
- `removeTodo(id)` - Delete todo
- `toggleTodoStatus({ id, status })` - Update todo status

### Regular Actions:
- `clearError()` - Clear error state
- `setTodos(todos)` - Manually set todos (for optimistic updates)

## Usage Example

```jsx
import React, { useEffect } from 'react'
import { useAppDispatch, useAppSelector } from '../store/hooks'
import { fetchTodos, addTodo, editTodo, removeTodo, toggleTodoStatus } from '../slices/ToDo'

const TodoComponent = () => {
  const dispatch = useAppDispatch()
  const { todos, loading, error } = useAppSelector((state) => state.todo)

  // Fetch todos on component mount
  useEffect(() => {
    dispatch(fetchTodos())
  }, [dispatch])

  // Add new todo
  const handleAddTodo = async () => {
    const result = await dispatch(addTodo({
      name: 'New Todo',
      description: 'Todo description',
      status: 'pending'
    }))
    
    if (addTodo.fulfilled.match(result)) {
      console.log('Todo created:', result.payload)
    } else {
      console.error('Error:', result.payload)
    }
  }

  // Update todo
  const handleEditTodo = async (id) => {
    const result = await dispatch(editTodo({
      id,
      name: 'Updated Name',
      description: 'Updated description',
      status: 'completed'
    }))
    
    if (editTodo.fulfilled.match(result)) {
      console.log('Todo updated:', result.payload)
    }
  }

  // Delete todo
  const handleDeleteTodo = async (id) => {
    const result = await dispatch(removeTodo(id))
    
    if (removeTodo.fulfilled.match(result)) {
      console.log('Todo deleted')
    }
  }

  // Toggle status
  const handleToggleStatus = async (id, currentStatus) => {
    const newStatus = currentStatus === 'pending' ? 'completed' : 'pending'
    await dispatch(toggleTodoStatus({ id, status: newStatus }))
  }

  if (loading) return <div>Loading...</div>
  if (error) return <div>Error: {error}</div>

  return (
    <div>
      <button onClick={handleAddTodo}>Add Todo</button>
      {todos.map(todo => (
        <div key={todo.id}>
          <h3>{todo.name}</h3>
          <p>{todo.description}</p>
          <p>Status: {todo.status}</p>
          <button onClick={() => handleEditTodo(todo.id)}>Edit</button>
          <button onClick={() => handleDeleteTodo(todo.id)}>Delete</button>
          <button onClick={() => handleToggleStatus(todo.id, todo.status)}>
            Toggle Status
          </button>
        </div>
      ))}
    </div>
  )
}
```

## State Structure

```javascript
{
  todo: {
    todos: [],           // Array of todo objects
    loading: false,      // Loading state
    error: null          // Error message if any
  }
}
```

## Backend API Endpoints Expected

- `GET /todos` - Get all todos
- `GET /todos/:id` - Get single todo
- `POST /todos` - Create todo
- `PUT /todos/:id` - Update todo
- `PATCH /todos/:id` - Partial update (status)
- `DELETE /todos/:id` - Delete todo

## Todo Object Structure

```javascript
{
  id: number | string,
  name: string,
  description: string,
  status: 'pending' | 'completed' | 'in_progress', // Adjust based on your backend
  // ... other fields from your backend
}
```
