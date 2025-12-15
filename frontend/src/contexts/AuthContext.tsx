import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { message } from 'antd';
import { authApi } from '../services/api';

interface ApiResponse<T = any> {
  success: boolean;
  message?: string;
  data?: T;
  user?: User;
}

interface User {
  id: number;
  username: string;
  email: string;
  is_admin: boolean;
}

interface AuthContextType {
  user: User | null;
  login: (username: string, password: string) => Promise<boolean>;
  logout: () => void;
  register: (username: string, email: string, password: string) => Promise<boolean>;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // 检查本地存储的用户信息
    const savedUser = localStorage.getItem('user');
    if (savedUser) {
      try {
        const userData = JSON.parse(savedUser);
        // 验证用户数据是否完整
        if (userData && userData.id && userData.username) {
          setUser(userData);
        } else {
          // 数据不完整，清除本地存储
          localStorage.removeItem('user');
        }
      } catch (error) {
        // 解析失败，清除本地存储
        localStorage.removeItem('user');
      }
    }
    setLoading(false);
  }, []);

  const login = async (username: string, password: string): Promise<boolean> => {
    try {
      const response = await authApi.login(username, password);
      if (response.success) {
        setUser(response.user!);
        localStorage.setItem('user', JSON.stringify(response.user));
        message.success('登录成功');
        return true;
      } else {
        message.error(response.message || '登录失败');
        return false;
      }
    } catch (error) {
      message.error('登录失败，请检查网络连接');
      return false;
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('user');
    message.success('已退出登录');
  };

  const register = async (username: string, email: string, password: string): Promise<boolean> => {
    try {
      const response = await authApi.register(username, email, password);
      if (response.success) {
        message.success('注册成功，请登录');
        return true;
      } else {
        message.error(response.message || '注册失败');
        return false;
      }
    } catch (error) {
      message.error('注册失败，请检查网络连接');
      return false;
    }
  };

  const value = {
    user,
    login,
    logout,
    register,
    loading,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
