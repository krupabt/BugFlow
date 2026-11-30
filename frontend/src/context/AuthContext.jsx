import React, { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../api';

const AuthContext = createContext(null);

export function getRoleDashboardPath(role) {
  const norm = (role || '').toUpperCase().replace(/ /g, '_');
  switch (norm) {
    case 'ADMIN':
    case 'ADMINISTRATOR':
      return '/admin/dashboard';
    case 'PROJECT_MANAGER':
      return '/manager/dashboard';
    case 'DEVELOPER':
      return '/developer/dashboard';
    case 'TESTER':
      return '/tester/dashboard';
    default:
      return '/developer/dashboard';
  }
}

export function formatRole(role) {
  const norm = (role || '').toUpperCase().replace(/ /g, '_');
  switch (norm) {
    case 'ADMIN':
    case 'ADMINISTRATOR':
      return 'Admin';
    case 'PROJECT_MANAGER':
      return 'Project Manager';
    case 'DEVELOPER':
      return 'Developer';
    case 'TESTER':
      return 'Tester';
    default:
      return role || 'Developer';
  }
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('bugflow_token'));
  const [user, setUser] = useState(() => {
    try {
      const stored = localStorage.getItem('bugflow_user');
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  });
  // Fast-path: if token and user already exist in localStorage, do not block initial render!
  const [loading, setLoading] = useState(() => {
    const hasToken = !!localStorage.getItem('bugflow_token');
    const hasUser = !!localStorage.getItem('bugflow_user');
    return hasToken && !hasUser;
  });

  useEffect(() => {
    async function loadUser() {
      if (token) {
        try {
          const res = await api.getMe();
          setUser(res.user);
          localStorage.setItem('bugflow_user', JSON.stringify(res.user));
        } catch (err) {
          console.warn('Session expired or invalid token:', err);
          logout();
        }
      } else {
        localStorage.removeItem('bugflow_user');
      }
      setLoading(false);
    }
    loadUser();
  }, [token]);

  const login = async (username, password) => {
    const res = await api.login(username, password);
    localStorage.setItem('bugflow_token', res.access_token);
    localStorage.setItem('bugflow_user', JSON.stringify(res.user));
    setToken(res.access_token);
    setUser(res.user);
    return res.user;
  };

  const register = async (userData) => {
    const res = await api.register(userData);
    localStorage.setItem('bugflow_token', res.access_token);
    localStorage.setItem('bugflow_user', JSON.stringify(res.user));
    setToken(res.access_token);
    setUser(res.user);
    return res.user;
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch {
      // Ignore network errors on logout
    }
    localStorage.removeItem('bugflow_token');
    localStorage.removeItem('bugflow_user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, getRoleDashboardPath, formatRole }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
