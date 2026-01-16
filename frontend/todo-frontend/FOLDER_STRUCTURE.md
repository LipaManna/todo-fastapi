# Project Folder Structure

This document outlines the folder structure for the Todo Frontend application.

## Directory Structure

```
src/
├── api/                    # API services and configuration
│   ├── config.js          # API base configuration
│   ├── index.js           # API exports
│   └── services/          # API service files
│       ├── authService.js # Authentication API
│       └── todoService.js # Todo CRUD API
│
├── components/             # React components
│   ├── common/            # Reusable UI components
│   │   ├── Button.jsx
│   │   ├── Input.jsx
│   │   ├── Loader.jsx
│   │   └── index.js
│   ├── layout/            # Layout components
│   │   ├── Header.jsx
│   │   ├── Footer.jsx
│   │   └── index.js
│   └── todo/              # Todo-specific components
│       ├── TodoItem.jsx
│       ├── TodoList.jsx
│       ├── TodoForm.jsx
│       └── index.js
│
├── context/               # React Context providers
│   ├── AuthContext.jsx   # Authentication state
│   └── TodoContext.jsx   # Todo state management
│
├── hooks/                 # Custom React hooks
│   ├── useAuth.js        # Auth hook
│   ├── useTodo.js        # Todo hook
│   └── useLocalStorage.js # LocalStorage hook
│
├── pages/                 # Page components
│   ├── Home.jsx
│   ├── Login.jsx
│   ├── Signup.jsx
│   ├── Dashboard.jsx
│   └── Todos.jsx
│
├── styles/                # Stylesheets
│   ├── variables.css     # CSS variables
│   └── components.css    # Component styles
│
├── utils/                 # Utility functions
│   ├── api.js           # API helper functions
│   ├── validators.js    # Validation functions
│   ├── formatters.js    # Formatting functions
│   ├── helpers.js       # General helpers
│   └── index.js
│
├── constants/             # Application constants
│   └── index.js          # Routes, endpoints, storage keys
│
├── assets/                # Static assets
│   └── react.svg
│
├── App.jsx                # Main App component
├── App.css                # App styles
├── main.jsx               # Application entry point
└── index.css              # Global styles
```

## Folder Descriptions

### `/api`
Contains all API-related code including configuration, services, and API calls.

### `/components`
React components organized by purpose:
- **common/**: Reusable UI components (Button, Input, Loader, etc.)
- **layout/**: Layout components (Header, Footer, etc.)
- **todo/**: Todo-specific components

### `/context`
React Context providers for global state management (Auth, Todos).

### `/hooks`
Custom React hooks for reusable logic.

### `/pages`
Page-level components that represent different routes/views.

### `/styles`
CSS files organized by purpose (variables, components).

### `/utils`
Utility functions for validation, formatting, API calls, and helpers.

### `/constants`
Application-wide constants (routes, API endpoints, storage keys).

## Best Practices

1. **Components**: Keep components small and focused on a single responsibility
2. **Hooks**: Extract reusable logic into custom hooks
3. **Context**: Use Context for global state that multiple components need
4. **Utils**: Keep utility functions pure and testable
5. **Constants**: Centralize all constants to avoid magic strings/numbers
6. **Index files**: Use index.js files for cleaner imports
