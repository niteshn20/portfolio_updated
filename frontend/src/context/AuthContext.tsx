import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { adminApi } from '../api/adminApi';
import { ApiError } from '../types/api';

interface AuthContextType {
  isAuthenticated: boolean;
  username: string | null;
  isLoading: boolean;
  login: (username: string, password: string) => Promise<{ success: boolean; error?: string }>;
  logout: () => Promise<void>;
  checkAuthStatus: () => Promise<boolean>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);
  const [username, setUsername] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const checkAuthStatus = useCallback(async (): Promise<boolean> => {
    try {
      const data = await adminApi.getAuthStatus();
      if (data.authenticated) {
        setIsAuthenticated(true);
        setUsername(data.username || 'Admin');
        return true;
      }
      setIsAuthenticated(false);
      setUsername(null);
      return false;
    } catch {
      setIsAuthenticated(false);
      setUsername(null);
      return false;
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    checkAuthStatus();
  }, [checkAuthStatus]);

  const login = async (user: string, pass: string): Promise<{ success: boolean; error?: string }> => {
    try {
      const result = await adminApi.login({ username: user, password: pass });
      if (result.success) {
        await checkAuthStatus();
        return { success: true };
      }
      return {
        success: false,
        error: 'Wrong username or password.',
      };
    } catch (err) {
      if (err instanceof ApiError) {
        return {
          success: false,
          error: err.message || 'Wrong username or password.',
        };
      }
      return {
        success: false,
        error: 'Network or server communication error. Please try again.',
      };
    }
  };

  const logout = async (): Promise<void> => {
    try {
      await adminApi.logout();
    } catch {
      // Ignore network errors on logout
    } finally {
      setIsAuthenticated(false);
      setUsername(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        isAuthenticated,
        username,
        isLoading,
        login,
        logout,
        checkAuthStatus,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
