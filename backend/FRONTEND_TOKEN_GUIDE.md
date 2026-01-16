# Frontend JWT Token Handling Guide

## ⚠️ Security Warning

**The backend now uses httpOnly cookies for token storage (most secure method).**

- ✅ **httpOnly Cookies** (Recommended) - Tokens stored securely, not accessible to JavaScript
- ⚠️ **localStorage** - Vulnerable to XSS attacks, use only if necessary
- ⚠️ **sessionStorage** - Same XSS risks as localStorage

## 1. Recommended: httpOnly Cookies (Most Secure)

The backend automatically stores tokens in httpOnly cookies. You don't need to manually store tokens!

### Login (Tokens Automatically Stored in Cookies)

```javascript
// Login - tokens are automatically stored in httpOnly cookies
const response = await fetch('http://localhost:8000/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  credentials: 'include', // IMPORTANT: Include cookies
  body: JSON.stringify({ email, password })
});

const data = await response.json();
// Tokens are in httpOnly cookies - NOT accessible via JavaScript
// You can store user data if needed
localStorage.setItem('user', JSON.stringify(data.user));
```

### Making Authenticated Requests

```javascript
// Fetch with credentials - cookies sent automatically
const response = await fetch('http://localhost:8000/user/me', {
  method: 'GET',
  credentials: 'include', // IMPORTANT: Send cookies
  headers: {
    'Content-Type': 'application/json'
  }
});

const userData = await response.json();
```

### Axios Configuration (Recommended)

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  withCredentials: true, // IMPORTANT: Send cookies with requests
});

// No need to manually add Authorization header!
// Tokens are automatically sent via httpOnly cookies

// Make request
api.get('/user/me')
  .then(response => console.log(response.data))
  .catch(error => console.error(error));
```

### Automatic Token Refresh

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

### Logout

```javascript
// Logout - clears cookies
api.post('/logout', {}, { withCredentials: true })
  .then(() => {
    localStorage.removeItem('user'); // Clear user data
    window.location.href = '/login';
  });
```

---

## 2. Alternative: localStorage (⚠️ Less Secure - XSS Vulnerable)

**⚠️ WARNING: localStorage is vulnerable to XSS attacks. Only use if you cannot use httpOnly cookies.**

### Storing Tokens After Login

```javascript
// After successful login
const response = await fetch('http://localhost:8000/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email, password })
});

const data = await response.json();

// Store tokens (⚠️ Vulnerable to XSS)
localStorage.setItem('access_token', data.access_token);
localStorage.setItem('refresh_token', data.refresh_token);
localStorage.setItem('user', JSON.stringify(data.user));
```

### Sending Token in API Requests

```javascript
// Using Fetch API
const accessToken = localStorage.getItem('access_token');

const response = await fetch('http://localhost:8000/user/me', {
  method: 'GET',
  headers: {
    'Authorization': `Bearer ${accessToken}`,
    'Content-Type': 'application/json'
  }
});

const userData = await response.json();
```

### Using Axios with localStorage

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000'
});

// Request interceptor - adds token to every request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Use it
const response = await api.get('/user/me');
```

### Token Refresh with localStorage

```javascript
// Handle 401 errors and refresh token
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        
        const response = await axios.post(
          'http://localhost:8000/refresh',
          { refresh_token: refreshToken }
        );

        const { access_token } = response.data;
        localStorage.setItem('access_token', access_token);

        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        return api(originalRequest);
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);
```

---

## 3. React Example (httpOnly Cookies - Recommended)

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
      alert('Invalid credentials');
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

---


## 5. Security Best Practices

### ✅ Recommended (httpOnly Cookies)
1. **Use httpOnly Cookies** - Prevents XSS attacks, tokens not accessible to JavaScript
2. **HTTPS Only** - Always use HTTPS in production
3. **Token Expiration** - Short-lived access tokens (30 min)
4. **CSRF Protection** - Backend uses SameSite cookie attribute
5. **Automatic Handling** - Browser handles cookies automatically

### ⚠️ If Using localStorage (Less Secure)
1. **Sanitize Input** - Prevent XSS attacks
2. **Content Security Policy** - Implement CSP headers
3. **Token Expiration** - Short-lived access tokens
4. **Clear on Logout** - Always clear tokens on logout
5. **HTTPS Only** - Always use HTTPS in production

---

## 6. Quick Test (httpOnly Cookies)

```javascript
// Test login (tokens stored in cookies)
fetch('http://localhost:8000/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  credentials: 'include', // IMPORTANT
  body: JSON.stringify({
    email: 'your@email.com',
    password: 'yourpassword'
  })
})
.then(res => res.json())
.then(data => {
  console.log('User:', data.user);
  // Tokens are in cookies, not accessible via JavaScript
});

// Test protected endpoint (cookies sent automatically)
fetch('http://localhost:8000/user/me', {
  credentials: 'include' // IMPORTANT
})
.then(res => res.json())
.then(data => console.log('User:', data));
```

---

## 7. CORS Configuration

Make sure your frontend requests include credentials:

```javascript
// Fetch
fetch(url, {
  credentials: 'include' // Required for cookies
});

// Axios
axios.create({
  withCredentials: true // Required for cookies
});
```

Backend CORS is already configured to allow credentials in `app/core/config.py`.

---

## Summary

### ✅ **Recommended Approach (httpOnly Cookies)**
- Tokens stored in httpOnly cookies (not accessible to JavaScript)
- Frontend uses `credentials: 'include'` or `withCredentials: true`
- No manual token storage needed
- Automatic token refresh on 401 errors
- Most secure method - prevents XSS attacks

### ⚠️ **Alternative (localStorage)**
- Tokens stored in localStorage (accessible to JavaScript)
- Manual token management required
- Vulnerable to XSS attacks
- Use only if httpOnly cookies are not possible

**For maximum security, always use the httpOnly cookie approach!**
