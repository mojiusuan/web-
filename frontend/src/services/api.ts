import axios from 'axios';

// 动态API地址配置
const getApiBaseUrl = () => {
  // 检查环境变量
  const envApiUrl = process.env.REACT_APP_API_URL;
  if (envApiUrl) {
    return envApiUrl;
  }
  
  // 根据当前域名动态配置
  const hostname = window.location.hostname;
  
  // 根据协议选择端口
  const protocol = window.location.protocol;
  const port = protocol === 'https:' ? '8443' : '5000';
  
  // 开发环境：支持HTTPS和HTTP
  if (hostname === 'localhost' || hostname === '127.0.0.1') {
    return `${protocol}//${hostname}:${port}/api`;
  }
  
  // 局域网访问：支持HTTPS和HTTP
  if (hostname.match(/^192\.168\./) || hostname.match(/^10\./) || hostname.match(/^172\./)) {
    return `${protocol}//${hostname}:${port}/api`;
  }
  
  // 其他情况：优先HTTPS
  return `${protocol}//${hostname}:${port}/api`;
};

const API_BASE_URL = getApiBaseUrl();

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const user = localStorage.getItem('user');
    if (user) {
      const userData = JSON.parse(user);
      // 添加用户ID到请求头
      config.headers['X-User-ID'] = userData.id;
      // 添加认证头
      config.headers['Authorization'] = `Bearer ${userData.id}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    // HTTPS连接失败时自动降级到HTTP
    if (error.code === 'ERR_CONNECTION_REFUSED' && 
        error.config?.url?.includes('https://')) {
      console.warn('HTTPS连接失败，尝试降级到HTTP...');
      
      // 更新API基础URL为HTTP
      const httpUrl = error.config.url.replace('https://', 'http://').replace(':443', ':5000');
      
      // 重新发起请求
      return api.request({
        ...error.config,
        url: httpUrl
      });
    }
    
    if (error.response?.status === 401) {
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: (username: string, password: string): Promise<any> =>
    api.post('/auth/login', { username, password }),
  
  logout: (): Promise<any> =>
    api.post('/auth/logout'),
  
  register: (username: string, email: string, password: string): Promise<any> =>
    api.post('/auth/register', { username, email, password }),
  
  getProfile: (): Promise<any> =>
    api.get('/user/profile'),
};

export const documentApi = {
  getDocuments: () =>
    api.get('/documents'),
  
  uploadDocument: (formData: FormData) =>
    api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    }),
  
  deleteDocument: (id: number) =>
    api.delete(`/documents/${id}`),
  
  updateDocument: (id: number, data: any) =>
    api.put(`/documents/${id}`, data),
  
  downloadDocument: (id: number) =>
    api.get(`/documents/${id}/download`, {
      responseType: 'blob',
    }),
};

export const folderApi = {
  getFolders: () =>
    api.get('/folders'),
  
  createFolder: (name: string, parentId?: number) =>
    api.post('/folders', { name, parent_id: parentId }),
  
  updateFolder: (id: number, data: { name?: string; parent_id?: number }) =>
    api.put(`/folders/${id}`, data),
  
  deleteFolder: (id: number) =>
    api.delete(`/folders/${id}`),
};

export const adminApi = {
  getUsers: (): Promise<any> =>
    api.get('/admin/users'),
  
  updateUser: (id: number, data: any): Promise<any> =>
    api.put(`/admin/users/${id}`, data),
  
  deleteUser: (id: number): Promise<any> =>
    api.delete(`/admin/users/${id}`),
  
  batchDeleteUsers: (userIds: number[]): Promise<any> =>
    api.post('/admin/users/batch-delete', { user_ids: userIds }),
  
  getUserLogs: (params?: {
    limit?: number;
    action_type?: string;
    search?: string;
    start_date?: string;
    end_date?: string;
  }): Promise<any> =>
    api.get('/admin/user-logs', { params }),
};

export default api;
