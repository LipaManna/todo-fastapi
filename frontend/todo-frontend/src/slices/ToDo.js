import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import {
  getTodos as getTodosApi,
  createTodo as createTodoApi,
  updateTodo as updateTodoApi,
  deleteTodo as deleteTodoApi,
  updateTodoStatus as updateTodoStatusApi,
} from '../api/services/todoService'

// Async thunks for API calls
export const fetchTodos = createAsyncThunk(
  'todo/fetchTodos',
  async (_, { rejectWithValue }) => {
    try {
      const todos = await getTodosApi()
      return todos
    } catch (error) {
      return rejectWithValue(error.message || 'Failed to fetch todos')
    }
  }
)

export const addTodo = createAsyncThunk(
  'todo/addTodo',
  async (todoData, { rejectWithValue }) => {
    try {
      const todo = await createTodoApi(todoData)
      return todo
    } catch (error) {
      return rejectWithValue(error.message || 'Failed to create todo')
    }
  }
)

export const editTodo = createAsyncThunk(
  'todo/editTodo',
  async ({ id, ...todoData }, { rejectWithValue }) => {
    try {
      const todo = await updateTodoApi(id, todoData)
      return todo
    } catch (error) {
      return rejectWithValue(error.message || 'Failed to update todo')
    }
  }
)

export const removeTodo = createAsyncThunk(
  'todo/removeTodo',
  async (id, { rejectWithValue }) => {
    try {
      await deleteTodoApi(id)
      return id
    } catch (error) {
      return rejectWithValue(error.message || 'Failed to delete todo')
    }
  }
)

export const toggleTodoStatus = createAsyncThunk(
  'todo/toggleTodoStatus',
  async ({ id, status }, { rejectWithValue }) => {
    try {
      const todo = await updateTodoStatusApi(id, status)
      return todo
    } catch (error) {
      return rejectWithValue(error.message || 'Failed to update todo status')
    }
  }
)

const initialState = {
  todos: [],
  loading: false,
  error: null,
}

const todoSlice = createSlice({
  name: 'todo',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null
    },
    // Optional: Optimistic update for immediate UI feedback
    setTodos: (state, action) => {
      state.todos = action.payload
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch todos
      .addCase(fetchTodos.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(fetchTodos.fulfilled, (state, action) => {
        state.loading = false
        state.todos = action.payload
        state.error = null
      })
      .addCase(fetchTodos.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      // Add todo
      .addCase(addTodo.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(addTodo.fulfilled, (state, action) => {
        state.loading = false
        state.todos.push(action.payload)
        state.error = null
      })
      .addCase(addTodo.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      // Edit todo
      .addCase(editTodo.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(editTodo.fulfilled, (state, action) => {
        state.loading = false
        const index = state.todos.findIndex(todo => todo.id === action.payload.id)
        if (index !== -1) {
          state.todos[index] = action.payload
        }
        state.error = null
      })
      .addCase(editTodo.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      // Delete todo
      .addCase(removeTodo.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(removeTodo.fulfilled, (state, action) => {
        state.loading = false
        state.todos = state.todos.filter(todo => todo.id !== action.payload)
        state.error = null
      })
      .addCase(removeTodo.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      // Toggle todo status
      .addCase(toggleTodoStatus.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(toggleTodoStatus.fulfilled, (state, action) => {
        state.loading = false
        const index = state.todos.findIndex(todo => todo.id === action.payload.id)
        if (index !== -1) {
          state.todos[index] = action.payload
        }
        state.error = null
      })
      .addCase(toggleTodoStatus.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
  },
})

export const { clearError, setTodos } = todoSlice.actions
export default todoSlice.reducer