# 部署指南

## Windows 部署

### 1. 环境准备

#### 安装必要软件
```bash
# 1. 安装 Python 3.8+
# 下载地址: https://www.python.org/downloads/

# 2. 安装 Node.js 16+
# 下载地址: https://nodejs.org/

# 3. 安装 SQL Server
# 下载地址: https://www.microsoft.com/zh-cn/sql-server/sql-server-downloads
```

#### 验证安装
```bash
python --version
node --version
npm --version
```

### 2. 数据库配置

#### 安装 SQL Server
1. 下载并安装 SQL Server Express
2. 安装 SQL Server Management Studio (SSMS)
3. 启动 SQL Server 服务

#### 创建数据库
1. 打开 SSMS
2. 连接到本地 SQL Server 实例
3. 执行以下 SQL 创建数据库：
```sql
CREATE DATABASE document_system;
GO
```

#### 执行初始化脚本
1. 打开 `database/init.sql`
2. 在 SSMS 中执行完整脚本
3. 验证表创建成功

### 3. 后端部署

#### 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

#### 配置环境变量
编辑 `backend/config.env`：
```
DATABASE_URL=mssql+pyodbc://sa:你的密码@localhost:1433/document_system?driver=ODBC+Driver+17+for+SQL+Server
SECRET_KEY=your-secret-key-here
```

#### 生成SSL证书
```bash
cd backend
python generate_cert.py
```

#### 启动后端服务
```bash
python app.py
```

### 4. 前端部署

#### 安装依赖
```bash
cd frontend
npm install
```

#### 启动前端服务
```bash
npm start
```

### 5. 访问系统

- **HTTP**: http://localhost:3000
- **HTTPS**: https://localhost:443
- **默认账号**: admin / admin123

---

## Linux 部署

### 1. 环境准备

#### 安装必要软件
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip nodejs npm sql-server

# CentOS/RHEL
sudo yum install python3 python3-pip nodejs npm sql-server
```

#### 验证安装
```bash
python3 --version
node --version
npm --version
```

### 2. 数据库配置

#### 安装 SQL Server
```bash
# Ubuntu/Debian
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
sudo add-apt-repository "$(wget -qO- https://packages.microsoft.com/config/ubuntu/20.04/mssql-server-2019.list)"
sudo apt-get update
sudo apt-get install -y mssql-server

# 配置 SQL Server
sudo /opt/mssql/bin/mssql-conf setup
```

#### 创建数据库
```bash
# 使用 sqlcmd
sqlcmd -S localhost -U sa -P '你的密码' -Q "CREATE DATABASE document_system;"
```

#### 执行初始化脚本
```bash
sqlcmd -S localhost -U sa -P '你的密码' -i database/init.sql
```

### 3. 后端部署

#### 创建虚拟环境
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

#### 安装依赖
```bash
pip install -r requirements.txt
```

#### 配置环境变量
编辑 `backend/config.env`：
```
DATABASE_URL=mssql+pyodbc://sa:你的密码@localhost:1433/document_system?driver=ODBC+Driver+17+for+SQL+Server
SECRET_KEY=your-secret-key-here
```

#### 生成SSL证书
```bash
python3 generate_cert.py
```

#### 启动后端服务
```bash
python3 app.py
```

### 4. 前端部署

#### 安装依赖
```bash
cd frontend
npm install
```

#### 构建生产版本
```bash
npm run build
```

#### 启动前端服务
```bash
npm start
```

### 5. 系统服务配置

#### 创建后端服务
```bash
sudo nano /etc/systemd/system/document-system-backend.service
```

内容：
```ini
[Unit]
Description=Document System Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/document-system/backend
ExecStart=/path/to/document-system/backend/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

#### 启用服务
```bash
sudo systemctl enable document-system-backend
sudo systemctl start document-system-backend
```

---

## 生产环境部署

### 使用 Nginx + Gunicorn

#### 1. 安装 Gunicorn
```bash
pip install gunicorn
```

#### 2. 配置 Gunicorn
创建 `backend/gunicorn.conf.py`：
```python
bind = "0.0.0.0:5000"
workers = 4
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 100
```

#### 3. 配置 Nginx
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static/ {
        alias /path/to/document-system/frontend/build/static/;
    }
}
```

#### 4. 启动服务
```bash
# 启动 Gunicorn
gunicorn -c gunicorn.conf.py app:app

# 启动 Nginx
sudo systemctl start nginx
```

---

## 故障排除

### 常见问题

#### 1. 数据库连接失败
```bash
# 检查 SQL Server 服务状态
sudo systemctl status mssql-server

# 检查端口是否开放
netstat -tlnp | grep 1433

# 测试连接
sqlcmd -S localhost -U sa -P '密码' -Q "SELECT 1"
```

#### 2. HTTPS 证书问题
```bash
# 重新生成证书
python3 generate_cert.py

# 检查证书文件权限
chmod 600 cert.pem key.pem
```

#### 3. 端口被占用
```bash
# 查看端口占用
netstat -tlnp | grep :5000
netstat -tlnp | grep :443

# 杀死进程
sudo kill -9 PID
```

#### 4. 权限问题
```bash
# 设置文件权限
chmod +x start.sh
chown -R www-data:www-data /path/to/document-system
```

### 日志查看

#### 后端日志
```bash
# 查看应用日志
tail -f backend/app.log

# 查看系统日志
journalctl -u document-system-backend -f
```

#### 前端日志
```bash
# 查看构建日志
npm run build 2>&1 | tee build.log
```

### 性能优化

#### 1. 数据库优化
- 创建适当的索引
- 定期清理日志表
- 配置连接池

#### 2. 前端优化
- 启用代码分割
- 压缩静态资源
- 使用CDN

#### 3. 服务器优化
- 配置缓存
- 启用压缩
- 优化工作进程数

---

## 安全建议

### 1. 生产环境安全
- 使用强密码
- 定期更新证书
- 配置防火墙
- 启用日志监控

### 2. 数据备份
```bash
# 数据库备份
sqlcmd -S localhost -U sa -P '密码' -Q "BACKUP DATABASE document_system TO DISK = '/backup/document_system.bak'"

# 文件备份
tar -czf uploads_backup.tar.gz uploads/
```

### 3. 监控告警
- 设置磁盘空间监控
- 配置服务状态监控
- 设置异常访问告警

---

**注意**: 本指南仅用于学习和实验目的，生产环境部署请根据实际需求进行调整。
