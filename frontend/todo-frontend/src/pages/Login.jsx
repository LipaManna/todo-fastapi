import React, { useState, useEffect } from 'react'
import { Form, Button } from 'react-bootstrap'
import { useNavigate, Navigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthProvider'
import { Toast } from 'react-bootstrap'


const Login = () => {
  const navigate = useNavigate();
  const { login, isAuthenticated, loading: authLoading } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  // Debug: Log when error changes
  useEffect(() => {
    if (error) {
      console.log('Error state updated:', error);
    }
  }, [error]);

  // Redirect if already authenticated
  if (authLoading) {
    return (
        <div>Loading...</div>
    );
  }

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    // Don't clear error immediately - let it persist if there was one
    setLoading(true);
    
    try {
      const response = await login({ email, password });
      // Check if response exists
      if (!response) {
        console.warn('No response received from login function');
        setError('No response from server. Please try again.');
        setLoading(false);
        return;
      }
      
      // Check for success
      if (response.success === true) {
        console.log('Login successful, navigating to dashboard');
        navigate('/dashboard');
        setLoading(false);
        return;
      }
      
      // Handle error case - response exists but success is false or undefined
      const errorMsg = response?.error || 'Login failed. Please check your credentials.';
      console.log('Setting error:', errorMsg, 'Response:', response);
      
      // Set error and loading state together to prevent re-render issues
      setError(errorMsg);
      setLoading(false);
      
    } catch (error) {
      // Handle any unexpected errors
      console.error('Login catch error:', error);
      const errorMsg = error?.message || error?.detail || error?.error || 'An unexpected error occurred. Please try again.';
      console.log('Setting error from catch:', errorMsg);
      setError(errorMsg);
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

export default Login
