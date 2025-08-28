'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';
import { authService, UserProfile } from '@/lib/api';

interface User {
  id: number;
  username: string;
  email: string;
}

interface AuthContextType {
  user: User | null;
  profile: UserProfile | null;
  isLoading: boolean;
  login: (token: string) => Promise<void>;
  logout: () => void;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isInitialized, setIsInitialized] = useState(false);

  const refreshProfile = async (retryCount = 0) => {
    try {
      const response = await authService.getCurrentUser();
      setProfile(response.data.profile);
      setUser(response.data.user);
      return true;
    } catch (error) {
      console.error('Failed to fetch user profile:', error);
      
      if (axios.isAxiosError(error)) {
        if (error.response?.status === 401) {
          // Only clear auth on confirmed 401 after initialization
          if (isInitialized) {
            setUser(null);
            setProfile(null);
            localStorage.removeItem('authToken');
          }
          return false;
        }
        
        // Retry on network errors (but not during initial load to prevent loops)
        if ((!error.response || error.code === 'NETWORK_ERROR') && retryCount < 2 && isInitialized) {
          await new Promise(resolve => setTimeout(resolve, 1000 * (retryCount + 1)));
          return refreshProfile(retryCount + 1);
        }
      }
      
      return false;
    }
  };

  const login = async (token: string) => {
    localStorage.setItem('authToken', token);
    await refreshProfile();
  };

  const logout = async () => {
    try {
      await authService.logout();
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      localStorage.removeItem('authToken');
      setUser(null);
      setProfile(null);
    }
  };

  useEffect(() => {
    const initAuth = async () => {
      try {
        const token = localStorage.getItem('authToken');
        if (token) {
          const success = await refreshProfile();
          // If refresh fails during init, clear the invalid token
          if (!success) {
            localStorage.removeItem('authToken');
            setUser(null);
            setProfile(null);
          }
        }
      } catch (error) {
        console.error('Auth initialization error:', error);
        localStorage.removeItem('authToken');
        setUser(null);
        setProfile(null);
      } finally {
        setIsInitialized(true);
        setIsLoading(false);
      }
    };

    initAuth();
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        profile,
        isLoading,
        login,
        logout,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};