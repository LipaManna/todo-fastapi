import React from 'react'
import { Button } from 'react-bootstrap'
import { useAuth } from '../auth/AuthProvider'
import { useNavigate } from 'react-router-dom'


const Logout = () => {
  const navigate = useNavigate();
  const { logout } = useAuth();
  
  const handleLogout = async () => {
    try {
      await logout();
      // Navigate after logout completes
      navigate('/auth/login', { replace: true });
    } catch (error) {
      console.error('Logout error:', error);
      // Navigate even if logout API fails
      navigate('/auth/login', { replace: true });
    }
  }
  return (
    <div>
      <Button variant="primary" onClick={handleLogout}>Logout</Button>
    </div>
  )
}

export default Logout
