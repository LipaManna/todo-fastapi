# Secure JWT Token Implementation Guide

## Security Risks of localStorage/Cookies

### ❌ **localStorage Risks:**
- **XSS Attacks**: JavaScript can access localStorage, making tokens vulnerable to cross-site scripting
- **No Automatic Expiration**: Tokens persist until manually cleared
- **Accessible to All Scripts**: Any script on the page can read tokens

### ❌ **Regular Cookies Risks:**
- **XSS Attacks**: JavaScript can still access cookies via `document.cookie`
- **CSRF Attacks**: Cookies are automatically sent with requests

### ✅ **httpOnly Cookies (Recommended):**
- **XSS Protection**: JavaScript cannot access httpOnly cookies
- **Automatic Handling**: Browsers automatically send cookies with requests
- **CSRF Protection**: Use `SameSite` attribute to prevent CSRF

## Implementation

### Backend Changes

The backend now uses **httpOnly cookies** to store tokens securely:

1. **Login** sets tokens in httpOnly cookies
2. **Refresh** updates access token cookie
3. **Logout** clears cookies
4. **Protected routes** read tokens from cookies (with header fallback)

### Frontend Implementation

#### 1. Login (No Token Storage Needed!)

```javascript
// Login - tokens are automatically stored in httpOnly cookies
const response = await fetch('http://localhost:8000/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  credentials: 'include', // IMPORTANT: Include cookies
  body: JSON.stringify({ email, password })
});

const data = await response.json();
// Tokens are in cookies, not accessible via JavaScript
// You can store user data if needed
localStorage.setItem('user', JSON.stringify(data.user));
```

#### 2. Making Authenticated Requests

```javascript
// Fetch with credentials
fetch('http://localhost:8000/user/me', {
  method: 'GET',
  credentials: 'include', // IMPORTANT: Send cookies
  headers: {
    'Content-Type': 'application/json'
  }
})
.then(res => res.json())
.then(data => console.log('User:', data));
```

#### 3. Axios Configuration

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  withCredentials: true, // IMPORTANT: Send cookies with requests
});

// No need to manually add Authorization header!
// Tokens are automatically sent via cookies

// Make request
api.get('/user/me')
  .then(response => console.log(response.data))
  .catch(error => console.error(error));
```

#### 4. Automatic Token Refresh

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  withCredentials: true, // Send cookies
});

// Handle 401 errors and refresh token
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        // Refresh token is in cookie, just call refresh endpoint
        await api.post('/refresh', {}, { withCredentials: true });
        
        // Retry original request (new access token is in cookie)
        return api(originalRequest);
      } catch (refreshError) {
        // Refresh failed - redirect to login
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default api;
```

#### 5. Logout

```javascript
// Logout - clears cookies
api.post('/logout', {}, { withCredentials: true })
  .then(() => {
    localStorage.removeItem('user'); // Clear user data
    window.location.href = '/login';
  });
```

## React Example

```javascript
// api.js
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  withCredentials: true, // Send cookies automatically
});

// Auto-refresh on 401
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401 && !error.config._retry) {
      error.config._retry = true;
      try {
        await api.post('/refresh');
        return api(error.config);
      } catch {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;
```

```javascript
// Login.jsx
import { useState } from 'react';
import api from './api';

function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    
    try {
      const response = await api.post('/login', { email, password });
      // Tokens are in httpOnly cookies - not accessible via JS
      localStorage.setItem('user', JSON.stringify(response.data.user));
      window.location.href = '/dashboard';
    } catch (error) {
      console.error('Login failed:', error);
    }
  };

  return (
    <form onSubmit={handleLogin}>
      <input
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        placeholder="Email"
      />
      <input
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="Password"
      />
      <button type="submit">Login</button>
    </form>
  );
}

export default Login;
```

```javascript
// Dashboard.jsx
import { useEffect, useState } from 'react';
import api from './api';

function Dashboard() {
  const [user, setUser] = useState(null);

  useEffect(() => {
    // Token is automatically sent via cookie
    api.get('/user/me')
      .then(response => setUser(response.data))
      .catch(error => {
        console.error('Failed to fetch user:', error);
        window.location.href = '/login';
      });
  }, []);

  const handleLogout = async () => {
    await api.post('/logout');
    localStorage.removeItem('user');
    window.location.href = '/login';
  };

  if (!user) return <div>Loading...</div>;

  return (
    <div>
      <h1>Welcome, {user.name}!</h1>
      <p>Email: {user.email}</p>
      <button onClick={handleLogout}>Logout</button>
    </div>
  );
}

export default Dashboard;
```

## Security Benefits

✅ **XSS Protection**: Tokens in httpOnly cookies cannot be accessed by JavaScript  
✅ **Automatic Expiration**: Cookies expire automatically  
✅ **CSRF Protection**: `SameSite` attribute prevents CSRF attacks  
✅ **No Manual Token Management**: Browser handles cookies automatically  
✅ **Secure by Default**: `Secure` flag ensures HTTPS-only in production  

## CORS Configuration

Make sure your backend CORS allows credentials:

```python
# Already configured in app/core/config.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS,
    allow_credentials=True,  # IMPORTANT: Allow cookies
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Environment Variables

Set in production:
```bash
COOKIE_SECURE=True  # HTTPS only
COOKIE_SAMESITE=strict  # or "lax" for better UX
```

## Summary

- ✅ Tokens stored in **httpOnly cookies** (not accessible to JavaScript)
- ✅ Frontend uses `credentials: 'include'` or `withCredentials: true`
- ✅ No manual token storage needed
- ✅ Automatic token refresh on 401 errors
- ✅ Secure logout clears cookies

This is the **most secure** way to handle JWT tokens in web applications!
