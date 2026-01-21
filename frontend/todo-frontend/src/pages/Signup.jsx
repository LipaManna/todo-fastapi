import React, { useState } from 'react'
import { Form, Button } from 'react-bootstrap'
import { useNavigate, Navigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthProvider'
import { Toast } from 'react-bootstrap'

const Signup = () => {
  const navigate = useNavigate();
  const { signup, isAuthenticated, loading: authLoading } = useAuth();
  const [name,setName] = useState('');
  const [email,setEmail] = useState('');
  const [password,setPassword] = useState('');
  const [confirmPassword,setConfirmPassword] = useState('');
  const [error,setError] = useState('');
  const [loading,setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try{
      const response = await signup({ name, email, password });
      console.log(response)
      if(response.success){
        navigate('/auth/login');
        setLoading(false);
        return;
      }
      const errorMsg = response?.error || 'Signup failed. Please check your credentials.';
      setError(errorMsg);
      setLoading(false);
    }catch(error){
      setError(error.message);
      setLoading(false);
    }finally{
      setLoading(false);
    }
  }

  const [showA, setShowA] = useState(true);
  const [showB, setShowB] = useState(true);

  const toggleShowA = () => setShowA(!showA);
  const toggleShowB = () => setShowB(!showB);

  return (
    <Form onSubmit={handleSubmit}>
      <Form.Group className="mb-3" controlId="formBasicEmail">
        <Form.Label>Name</Form.Label>
        <Form.Control 
          type="text" 
          placeholder="Enter name"  
          value={name}
          onChange={(e) => setName(e.target.value)} 
        />
      </Form.Group>
      <Form.Group className="mb-3" controlId="formBasicEmail">
        <Form.Label>Email address</Form.Label>
        <Form.Control 
          type="email" 
          placeholder="Enter email"  
          value={email}
          onChange={(e) => setEmail(e.target.value)} 
        />
      </Form.Group>

      <Form.Group className="mb-3" controlId="formBasicPassword">
        <Form.Label>Password</Form.Label>
        <Form.Control 
          type="password" 
          placeholder="Password" 
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
      </Form.Group>
      <Form.Group className="mb-3" controlId="formBasicPassword">
        <Form.Label>Confirm Password</Form.Label>
        <Form.Control 
          type="password" 
          placeholder="Confirm Password" 
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
        />
      </Form.Group>
      
      {error 
      && (
        <Toast onClose={toggleShowB} show={showB} animation={false}>
          <Toast.Body>{error}</Toast.Body>
        </Toast>
      )}
     
      
      <Button variant="primary" type="submit" disabled={loading}>
        {loading ? 'Logging in...' : 'Submit'}
      </Button>
    </Form>
  )
}

export default Signup
