import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import 'antd/dist/reset.css';

import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import DocumentManager from './pages/DocumentManager';
import FolderManager from './pages/FolderManager';
import UserProfile from './pages/UserProfile';
import UserManagement from './pages/UserManagement';
import Layout from './components/Layout';
import { AuthProvider } from './contexts/AuthContext';

const queryClient = new QueryClient();

// 在线文档管理系统主应用
function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ConfigProvider locale={zhCN}>
        <AuthProvider>
          <Router>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
                    <Route path="/" element={<Layout />}>
                      <Route index element={<Navigate to="/dashboard" replace />} />
                      <Route path="dashboard" element={<Dashboard />} />
                      <Route path="documents" element={<DocumentManager />} />
                      <Route path="folders" element={<FolderManager />} />
                      <Route path="users" element={<UserManagement />} />
                      <Route path="profile" element={<UserProfile />} />
                    </Route>
            </Routes>
          </Router>
        </AuthProvider>
      </ConfigProvider>
    </QueryClientProvider>
  );
}

export default App;