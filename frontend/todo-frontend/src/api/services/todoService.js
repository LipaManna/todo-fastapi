// Todo API service
// Handle CRUD operations for todos

import { apiGet, apiPost, apiPut, apiDelete } from '../../utils/api'

/**
 * Get all todos for the current user
 * @returns {Promise<Array>} Array of todos
 */
export const getTodos = async () => {
  try {
    const todos = await apiGet('/todos')
    return todos
  } catch (error) {
    throw error
  }
}

/**
 * Get a single todo by ID
 * @param {string|number} id - Todo ID
 * @returns {Promise<Object>} Todo object
 */
export const getTodoById = async (id) => {
  try {
    const todo = await apiGet(`/todos/${id}`)
    return todo
  } catch (error) {
    throw error
  }
}

/**
 * Create a new todo
 * @param {Object} todoData - Todo data { name, description, status }
 * @returns {Promise<Object>} Created todo
 */
export const createTodo = async (todoData) => {
  try {
    const todo = await apiPost('/todos', todoData)
    return todo
  } catch (error) {
    throw error
  }
}

/**
 * Update an existing todo
 * @param {string|number} id - Todo ID
 * @param {Object} todoData - Updated todo data
 * @returns {Promise<Object>} Updated todo
 */
export const updateTodo = async (id, todoData) => {
  try {
    const todo = await apiPut(`/todos/${id}`, todoData)
    return todo
  } catch (error) {
    throw error
  }
}

/**
 * Delete a todo
 * @param {string|number} id - Todo ID
 * @returns {Promise<void>}
 */
export const deleteTodo = async (id) => {
  try {
    await apiDelete(`/todos/${id}`)
  } catch (error) {
    throw error
  }
}

/**
 * Update todo status
 * @param {string|number} id - Todo ID
 * @param {string} status - New status (e.g., 'Pending', 'In Progress', 'Completed')
 * @returns {Promise<Object>} Updated todo
 */
export const updateTodoStatus = async (id, status) => {
  // Fetch the existing todo first to get all fields
  const existingTodo = await getTodoById(id)
  
  // Update with PUT using full todo object (backend requires full object)
  const updatedTodo = await apiPut(`/todos/${id}`, {
    ...existingTodo,
    status, // Override with new status
  })
  return updatedTodo
}
