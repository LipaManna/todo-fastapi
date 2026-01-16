// Authentication API service
// Handle login, signup, logout, token management with http-only cookies

import { apiGet, apiPost, apiPut } from '../../utils/api'

/**
 * Verify authentication status by checking current user
 * @returns {Promise<Object>} User data if authenticated, throws error if not
 */
export const verifyAuth = async () => {
  try {
    const userData = await apiGet('/auth/me')
    return userData
  } catch (error) {
    throw error
  }
}

/**
 * Login user
 * @param {Object} credentials - Login credentials { email, password }
 * @returns {Promise<Object>} Response data with user info
 */
export const login = async (credentials) => {
  try {
    const data = await apiPost('/auth/login', credentials)
    return data
  } catch (error) {
    throw error
  }
}

/**
 * Register new user
 * @param {Object} userData - User registration data { email, password, name, etc. }
 * @returns {Promise<Object>} Response data
 */
export const signup = async (userData) => {
  try {
    const data = await apiPost('/auth/register', userData)
    return data
  } catch (error) {
    throw error
  }
}

/**
 * Logout user (clears http-only cookie on backend)
 * @returns {Promise<void>}
 */
export const logout = async () => {
  try {
    await apiPost('/auth/logout', {})
  } catch (error) {
    // Log error but don't throw - logout should always succeed locally
    console.error('Logout API error:', error)
  }
}

/**
 * Update user information
 * @param {Object} userData - Updated user data
 * @returns {Promise<Object>} Updated user data
 */
export const updateUser = async (userData) => {
  try {
    const updatedUser = await apiPut('/auth/me', userData)
    return updatedUser
  } catch (error) {
    throw error
  }
}
