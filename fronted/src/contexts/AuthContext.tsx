import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import api from '../lib/api';
import { UserLogin, UserRegister, UserResponse, TokenResponse } from '../types/api';

interface User {
  id: string;
  email: string;
  full_name: string;
  created_at: string;
  role?: 'user' | 'admin';
  is_active?: boolean;
  last_login?: string;
}

interface AuthContextType {
  user: User | null;
  profile: UserResponse | null;
  loading: boolean;
  isAuthenticated: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string, fullName: string) => Promise<void>;
  signOut: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<UserResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    const token = api.getAccessToken();
    if (!token) {
      setUser(null);
      setProfile(null);
      setLoading(false);
      return;
    }

    try {
      const userResponse = await api.getCurrentUser();
      setProfile(userResponse);
      setUser({
        id: userResponse.id,
        email: userResponse.email,
        full_name: userResponse.full_name,
        created_at: userResponse.created_at,
        role: userResponse.role,
        is_active: userResponse.is_active,
        last_login: userResponse.last_login,
      });
    } catch (error) {
      console.error('Error fetching user:', error);
      // Token might be expired, clear it but don't throw
      api.logout();
      setUser(null);
      setProfile(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // Initial check - use a timeout to prevent hanging
    const timeout = setTimeout(() => {
      setLoading(false);
    }, 5000);

    refreshUser();

    return () => clearTimeout(timeout);
  }, [refreshUser]);

  const signIn = async (email: string, password: string) => {
    const response = await api.login({ email, password });
    
    // The API should return tokens, but if not, we still proceed
    if (response.access_token) {
      await refreshUser();
    }
  };

  const signUp = async (email: string, password: string, fullName: string) => {
    const response = await api.register({ email, password, full_name: fullName });

    if (response.access_token) {
      // Set the token first
      api.setAccessToken(response.access_token);

      // If user data is in the response, use it directly
      if (response.user) {
        setProfile(response.user);
        setUser({
          id: response.user.id,
          email: response.user.email,
          full_name: response.user.full_name,
          created_at: response.user.created_at,
        });
      } else {
        // Fallback to fetching user profile
        await refreshUser();
      }
    }
  };

  const signOut = async () => {
    await api.logout();
    setUser(null);
    setProfile(null);
  };

  const value = {
    user,
    profile,
    loading,
    isAuthenticated: !!user,
    signIn,
    signUp,
    signOut,
    refreshUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

