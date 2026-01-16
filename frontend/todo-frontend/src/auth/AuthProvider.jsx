import React, { createContext, useContext, useState, useEffect } from "react";
import {
  verifyAuth,
  login as loginApi,
  signup as signupApi,
  logout as logoutApi,
  updateUser as updateUserApi,
} from "../api/services/authService";

const AuthContext = createContext(null);


export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);


  const checkAuth = async () => {
    try {
      const userData = await verifyAuth();
      setUser(userData);
      setIsAuthenticated(true);
      localStorage.setItem("user", JSON.stringify(userData));
      return true;
    } catch (error) {
      console.error("Auth verification error:", error);
      setUser(null);
      setIsAuthenticated(false);
      localStorage.removeItem("user");
      return false;
    }
  };

  
  useEffect(() => {
    const initializeAuth = async () => {
      const storedUser = localStorage.getItem("user");
      if (storedUser) {
        try {
          const parsedUser = JSON.parse(storedUser);
          setUser(parsedUser);
          setIsAuthenticated(true);
          await checkAuth();
        } catch (error) {
          console.error("Error parsing stored user data:", error);
          localStorage.removeItem("user");
          await checkAuth();
        }
      }
      setLoading(false);
    };
    initializeAuth();
  }, []);

  // Login function
  const login = async (credentials) => {
    try {
      const data = await loginApi(credentials);
      const userData = data.user || { email: credentials.email };

     
      if (userData) {
        localStorage.setItem("user", JSON.stringify(userData));
      }

      setUser(userData);
      setIsAuthenticated(true);

      return { success: true, data };
    } catch (error) {
      console.error("Login error:", error);
      const errorMessage =
        error?.message ||
        error?.detail ||
        "Login failed. Please check your credentials.";

      return { success: false, error: errorMessage };
    }
  };

  // Signup function
  const signup = async (userData) => {
    try {
      setLoading(true);

      
      const data = await signupApi(userData);
      const authVerified = await checkAuth();
      if (!authVerified && data.user) {
        const user = data.user || { email: userData.email };
        setUser(user);
        setIsAuthenticated(true);
        localStorage.setItem("user", JSON.stringify(user));
      }

      return { success: true, data };
    } catch (error) {
      console.error("Signup error:", error);
      setUser(null);
      setIsAuthenticated(false);
      localStorage.removeItem("user");
      return { success: false, error: error.message };
    } finally {
      setLoading(false);
    }
  };

  // Logout function
  const logout = async () => {
    try {
      setLoading(true);

      
      await logoutApi();
    } catch (error) {
      console.error("Logout error:", error);
    } finally {
      localStorage.removeItem("user");
      setUser(null);
      setIsAuthenticated(false);
      setLoading(false);
    }
  };

  // Update user function
  const updateUser = async (userData) => {
    try {
      const updatedUser = await updateUserApi(userData);
      setUser(updatedUser);
      localStorage.setItem("user", JSON.stringify(updatedUser));
      return { success: true, user: updatedUser };
    } catch (error) {
      console.error("Update user error:", error);
      setUser(userData);
      localStorage.setItem("user", JSON.stringify(userData));
      return { success: false, error: error.message };
    }
  };

  const refreshAuth = async () => {
    setLoading(true);
    await checkAuth();
    setLoading(false);
  };

  const value = {
    user,
    isAuthenticated,
    loading,
    login,
    signup,
    logout,
    updateUser,
    refreshAuth,
    verifyAuth: checkAuth,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// Custom hook to use auth context
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};

export default AuthProvider;
