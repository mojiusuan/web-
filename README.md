# 在线文档管理系统

## 📋 项目简介

这是一个基于Web的在线文档管理系统，支持用户注册、登录、文档上传、下载、管理等功能。系统采用前后端分离架构，支持HTTPS和局域网访问。

## 🎯 功能特性

### 核心功能
- ✅ 用户注册/登录/退出
- ✅ 文档上传/下载/删除/编辑
- ✅ 文件夹创建/管理
- ✅ 文档分类和搜索
- ✅ 用户权限管理

### 高级功能
- ✅ 管理员用户管理（查看/删除/批量操作）
- ✅ 操作记录日志（仅管理员可见）
- ✅ 搜索和筛选功能
- ✅ HTTPS安全访问
- ✅ 局域网访问支持

### 技术特性
- ✅ 前后端分离架构
- ✅ 响应式设计
- ✅ 实时数据更新
- ✅ 文件类型验证
- ✅ 操作日志记录

## 🛠️ 技术栈

### 前端
- **React 18** - 用户界面框架
- **TypeScript** - 类型安全的JavaScript
- **Ant Design** - UI组件库
- **Vite** - 构建工具
- **React Router** - 路由管理
- **Axios** - HTTP客户端
- **React Query** - 数据获取和缓存

### 后端
- **Flask** - Python Web框架
- **Flask-SQLAlchemy** - 数据库ORM
- **Flask-Login** - 用户认证
- **Flask-CORS** - 跨域支持
- **PyODBC** - SQL Server连接

### 数据库
- **SQL Server** - 关系型数据库

### 部署
- **HTTPS** - SSL/TLS加密
- **局域网访问** - 支持校园网访问

## 📁 项目结构

```
document-system/
├── backend/                 # 后端代码
│   ├── app.py              # Flask主应用
│   ├── config.env          # 环境配置
│   ├── requirements.txt    # Python依赖
│   ├── cert.pem           # SSL证书
│   ├── key.pem            # SSL私钥
│   ├── generate_cert.py   # 证书生成脚本
│   └── uploads/           # 文件上传目录
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── components/    # 组件
│   │   ├── pages/         # 页面
│   │   ├── services/      # API服务
│   │   └── contexts/      # 上下文
│   ├── package.json       # 前端依赖
│   └── vite.config.ts     # Vite配置
├── database/              # 数据库脚本
│   └── init.sql          # 初始化SQL
├── start.bat             # 启动脚本
└── README.md             # 项目说明
```

## 🚀 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- SQL Server 2016+

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd document-system
   ```

2. **后端设置**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **数据库设置**
   - 创建SQL Server数据库 `document_system`
   - 执行 `database/init.sql` 脚本

4. **环境配置**
   - 修改 `backend/config.env` 中的数据库连接信息

5. **启动服务**
   ```bash
   # Windows
   start.bat
   
   # 或手动启动
   # 后端
   cd backend
   python app.py
   
   # 前端
   cd frontend
   npm start
   ```

### 访问地址
- **HTTP**: http://localhost:3000
- **HTTPS**: https://localhost:443
- **局域网**: http://[本机IP]:3000

### 默认账号
- **用户名**: admin
- **密码**: admin123

## 🔧 配置说明

### 数据库配置
修改 `backend/config.env`:
```
DATABASE_URL=mssql+pyodbc://用户名:密码@服务器:端口/数据库名?driver=ODBC+Driver+17+for+SQL+Server
```

### HTTPS配置
- 证书文件: `backend/cert.pem`
- 私钥文件: `backend/key.pem`
- 重新生成证书: `python backend/generate_cert.py`

### 局域网访问
- 确保防火墙允许5000和443端口
- 使用本机IP地址访问

## 📊 数据库设计

### 主要表结构
- `user` - 用户表
- `document` - 文档表
- `folder` - 文件夹表
- `permission` - 权限表
- `user_log` - 操作日志表

## 🔒 安全特性

- HTTPS加密传输
- 用户认证和授权
- 文件类型验证
- SQL注入防护
- XSS防护
- CSRF保护

## 🐛 故障排除

### 常见问题
1. **数据库连接失败**
   - 检查SQL Server服务状态
   - 验证连接字符串
   - 确认ODBC驱动安装

2. **HTTPS证书警告**
   - 点击"高级" -> "继续访问"
   - 重新生成证书

3. **局域网无法访问**
   - 检查防火墙设置
   - 确认端口开放
   - 使用正确IP地址

## 📝 开发说明

### API接口
- `GET /api/documents` - 获取文档列表
- `POST /api/documents/upload` - 上传文档
- `DELETE /api/documents/{id}` - 删除文档
- `GET /api/admin/users` - 获取用户列表（管理员）
- `GET /api/admin/user-logs` - 获取操作日志（管理员）

### 权限控制
- 普通用户：文档管理、个人设置
- 管理员：用户管理、操作日志、系统统计

## 📄 许可证

本项目仅用于学习和实验目的。

## 👥 贡献

欢迎提交Issue和Pull Request。

---

**注意**: 这是一个实验项目，请勿用于生产环境。