import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import apiClient from '../utils/apiClient';

const AuthContext = createContext(undefined);

export function AuthProvider({ children }) {
  const navigate = useNavigate();
  const [token, setToken] = useState(() =>
    localStorage.getItem('utopiahire_token')
  );
  const [user, setUser] = useState(() => {
    const stored = localStorage.getItem('utopiahire_user');
    return stored ? JSON.parse(stored) : null;
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (token) {
      localStorage.setItem('utopiahire_token', token);
    } else {
      localStorage.removeItem('utopiahire_token');
    }
  }, [token]);

  useEffect(() => {
    if (user) {
      localStorage.setItem('utopiahire_user', JSON.stringify(user));
    } else {
      localStorage.removeItem('utopiahire_user');
    }
  }, [user]);

  const login = async (email, password) => {
    setLoading(true);
    try {
      const response = await apiClient.post('/auth/login', { email, password });
      setToken(response.data.access_token);
      setUser(response.data.user);
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  };

  const register = async (payload) => {
    setLoading(true);
    try {
      const body = { ...payload };
      if (!body.gender) {
        delete body.gender; // avoid sending empty string to backend Optional enum
      }
      if (typeof body.email === 'string') {
        body.email = body.email.trim();
      }
      await apiClient.post('/auth/register', body);
      await login(payload.email, payload.password);
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    navigate('/login');
  };

  const value = useMemo(
    () => ({ token, user, login, register, logout, loading, setUser }),
    [token, user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
