// API utility functions
// Axios wrapper with automatic cookie handling

import axios from 'axios'
import { apiConfig } from '../api/config'

// Create axios instance with default config
const axiosInstance = axios.create({
  baseURL: apiConfig.baseURL,
  withCredentials: true, // Important: Always include cookies for http-only tokens
  headers: {
    'Content-Type': 'application/json',
    ...apiConfig.headers,
  },
})

/**
 * Make an API request with automatic cookie handling
 * @param {string} endpoint - API endpoint (e.g., '/auth/login')
 * @param {object} options - Axios request options (method, data, headers, etc.)
 * @returns {Promise} - Response data
 */
export const apiRequest = async (endpoint, options = {}) => {
  try {
    const response = await axiosInstance({
      url: endpoint,
      ...options,
      headers: {
        ...axiosInstance.defaults.headers,
        ...options.headers,
      },
    })

    return response.data
  } catch (error) {
    // Axios error handling
    if (error.response) {
      // Server responded with error status
      const errorData = error.response.data || {}
      
      // Handle validation errors (FastAPI returns detail as array)
      let errorMessage
      if (Array.isArray(errorData.detail)) {
        // Format validation errors
        errorMessage = errorData.detail
          .map((err) => {
            const field = err.loc ? err.loc.join('.') : 'field'
            return `${field}: ${err.msg}`
          })
          .join('; ')
      } else {
        // Single error message
        errorMessage = errorData.detail || errorData.message || `HTTP error! status: ${error.response.status}`
      }
      
      const apiError = new Error(errorMessage)
      apiError.response = errorData // Attach full error data for debugging
      apiError.status = error.response.status
      throw apiError
    } else if (error.request) {
      // Request was made but no response received
      throw new Error('Network error: No response from server')
    } else {
      // Something else happened
      throw new Error(error.message || 'An unexpected error occurred')
    }
  }
}

/**
 * GET request helper
 */
export const apiGet = (endpoint, options = {}) => {
  return apiRequest(endpoint, { ...options, method: 'GET' })
}

/**
 * POST request helper
 */
export const apiPost = (endpoint, data, options = {}) => {
  return apiRequest(endpoint, {
    ...options,
    method: 'POST',
    data, // Axios uses 'data' instead of 'body', and auto-stringifies JSON
  })
}

/**
 * PUT request helper
 */
export const apiPut = (endpoint, data, options = {}) => {
  return apiRequest(endpoint, {
    ...options,
    method: 'PUT',
    data, // Axios uses 'data' instead of 'body', and auto-stringifies JSON
  })
}

/**
 * DELETE request helper
 */
export const apiDelete = (endpoint, options = {}) => {
  return apiRequest(endpoint, { ...options, method: 'DELETE' })
}

/**
 * PATCH request helper
 */
export const apiPatch = (endpoint, data, options = {}) => {
  return apiRequest(endpoint, {
    ...options,
    method: 'PATCH',
    data, // Axios uses 'data' instead of 'body', and auto-stringifies JSON
  })
}
