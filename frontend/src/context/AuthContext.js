import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadUser = useCallback(async () => {
    const tokenAtStart = localStorage.getItem('access_token');
    if (!tokenAtStart) {
      setLoading(false);
      return;
    }

    try {
      const res = await api.get('/api/auth/me');
      setUser(res.data.user);
    } catch (err) {
      // Avoid clearing a newer token if login happened while this request was in flight.
      if (localStorage.getItem('access_token') === tokenAtStart) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        setUser(null);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  const login = async (email, password) => {
    const res = await api.post('/api/auth/login', { email, password });
    const payload = res?.data?.data || res?.data || {};
    const access_token = payload.access_token;
    const refresh_token = payload.refresh_token;
    const userData = payload.user || null;

    if (!access_token) {
      throw new Error('Login response missing access token');
    }

    localStorage.setItem('access_token', access_token);
    if (refresh_token) {
      localStorage.setItem('refresh_token', refresh_token);
    }
    if (userData) {
      setUser(userData);
    }
    return userData;
  };

  const register = async (arg1, arg2, arg3) => {
    const isObjectCall = typeof arg1 === 'object' && arg1 !== null;
    const username = isObjectCall ? (arg1.username ?? arg1.name ?? '') : arg1;
    const email = isObjectCall ? (arg1.email ?? '') : arg2;
    const password = isObjectCall ? (arg1.password ?? '') : arg3;

    if (!username || !email || !password) {
      throw new Error('Username, email and password are required');
    }

    const res = await api.post('/api/auth/register', { username, email, password });
    const payload = res?.data?.data || res?.data || {};
    const access_token = payload.access_token;
    const refresh_token = payload.refresh_token;
    const userData = payload.user;

    if (access_token) localStorage.setItem('access_token', access_token);
    if (refresh_token) localStorage.setItem('refresh_token', refresh_token);
    if (userData) setUser(userData);

    return userData ?? res.data;
  };

  const logout = async () => {
    try {
      await api.post('/api/auth/logout');
    } catch (err) {
      // proceed regardless
    }
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    setUser(null);
  };

  const updateProfile = async (data) => {
    const res = await api.put('/api/auth/me', data);
    setUser(res.data.user);
    return res.data.user;
  };

  const value = { user, loading, login, register, logout, updateProfile, loadUser };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
}
