import React from 'react'
import { Button } from 'react-bootstrap'
import { useAuth } from '../auth/AuthProvider'
import { useNavigate } from 'react-router-dom'


const Logout = () => {
const navigate = useNavigate();
const { logout } = useAuth();
const handleLogout = async () => {
    await logout();
    navigate('/auth/login');
}
  return (
    <div>
      <Button variant="primary" onClick={handleLogout}>Logout</Button>
    </div>
  )
}

export default Logout
