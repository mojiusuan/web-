-- 创建数据库
CREATE DATABASE document_system;
GO

USE document_system;
GO

-- 创建用户表
CREATE TABLE [user] (
    id INT IDENTITY(1,1) PRIMARY KEY,
    username NVARCHAR(80) NOT NULL UNIQUE,
    email NVARCHAR(120) NOT NULL UNIQUE,
    password_hash NVARCHAR(120) NOT NULL,
    is_admin BIT DEFAULT 0,
    created_at DATETIME2 DEFAULT GETDATE()
);

-- 创建文件夹表
CREATE TABLE folder (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(200) NOT NULL,
    parent_id INT NULL,
    user_id INT NOT NULL,
    created_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (parent_id) REFERENCES folder(id),
    FOREIGN KEY (user_id) REFERENCES [user](id)
);

-- 创建文档表
CREATE TABLE document (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(200) NOT NULL,
    filename NVARCHAR(200) NOT NULL,
    file_path NVARCHAR(500) NOT NULL,
    file_size INT NOT NULL,
    file_type NVARCHAR(50) NOT NULL,
    user_id INT NOT NULL,
    folder_id INT NULL,
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (user_id) REFERENCES [user](id),
    FOREIGN KEY (folder_id) REFERENCES folder(id)
);

-- 创建权限表
CREATE TABLE permission (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    document_id INT NULL,
    folder_id INT NULL,
    permission_type NVARCHAR(50) NOT NULL, -- 'read', 'write', 'admin'
    granted_by INT NOT NULL,
    created_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (user_id) REFERENCES [user](id),
    FOREIGN KEY (document_id) REFERENCES document(id),
    FOREIGN KEY (folder_id) REFERENCES folder(id),
    FOREIGN KEY (granted_by) REFERENCES [user](id)
);

-- 创建用户操作日志表
CREATE TABLE [user_log] (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    action NVARCHAR(100) NOT NULL,
    resource_type NVARCHAR(50) NOT NULL, -- 'document', 'folder', 'user'
    resource_id INT NULL,
    details NVARCHAR(500) NULL,
    ip_address NVARCHAR(45) NULL,
    user_agent NVARCHAR(500) NULL,
    created_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (user_id) REFERENCES [user](id)
);

-- 插入默认管理员用户
INSERT INTO [user] (username, email, password_hash, is_admin) 
VALUES ('admin', 'admin@example.com', 'admin123', 1);

-- 创建索引
CREATE INDEX IX_user_username ON [user](username);
CREATE INDEX IX_user_email ON [user](email);
CREATE INDEX IX_document_user_id ON document(user_id);
CREATE INDEX IX_document_folder_id ON document(folder_id);
CREATE INDEX IX_folder_user_id ON folder(user_id);
CREATE INDEX IX_folder_parent_id ON folder(parent_id);
CREATE INDEX IX_permission_user_id ON permission(user_id);
CREATE INDEX IX_user_log_user_id ON [user_log](user_id);
CREATE INDEX IX_user_log_created_at ON [user_log](created_at);

PRINT '数据库初始化完成！';
