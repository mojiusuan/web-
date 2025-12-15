-- ========================================
-- 数据库表结构更新脚本
-- 添加last_login字段到user表
-- ========================================

USE document_system;
GO

-- 检查last_login字段是否已存在
IF NOT EXISTS (
    SELECT * FROM sys.columns 
    WHERE object_id = OBJECT_ID('user') 
    AND name = 'last_login'
)
BEGIN
    -- 添加last_login字段
    ALTER TABLE [user] 
    ADD last_login DATETIME2 NULL;
    
    PRINT '✅ 已添加last_login字段到user表';
END
ELSE
BEGIN
    PRINT '⚠️  last_login字段已存在，跳过添加';
END
GO

-- 检查original_filename字段是否已存在（文档表）
IF NOT EXISTS (
    SELECT * FROM sys.columns 
    WHERE object_id = OBJECT_ID('document') 
    AND name = 'original_filename'
)
BEGIN
    -- 添加original_filename字段
    ALTER TABLE document 
    ADD original_filename NVARCHAR(200) NULL;
    
    PRINT '✅ 已添加original_filename字段到document表';
END
ELSE
BEGIN
    PRINT '⚠️  original_filename字段已存在，跳过添加';
END
GO

-- 更新现有用户的last_login为当前时间（如果为NULL）
UPDATE [user] 
SET last_login = GETDATE() 
WHERE last_login IS NULL;

PRINT '✅ 已更新现有用户的last_login时间';
GO

-- 更新现有文档的original_filename（如果为NULL）
UPDATE document 
SET original_filename = filename 
WHERE original_filename IS NULL;

PRINT '✅ 已更新现有文档的original_filename';
GO

-- 显示用户表结构
PRINT '📋 用户表结构：';
SELECT 
    COLUMN_NAME as '字段名',
    DATA_TYPE as '数据类型',
    IS_NULLABLE as '允许空值',
    COLUMN_DEFAULT as '默认值'
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_NAME = 'user'
ORDER BY ORDINAL_POSITION;
GO

-- 显示文档表结构
PRINT '📋 文档表结构：';
SELECT 
    COLUMN_NAME as '字段名',
    DATA_TYPE as '数据类型',
    IS_NULLABLE as '允许空值',
    COLUMN_DEFAULT as '默认值'
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_NAME = 'document'
ORDER BY ORDINAL_POSITION;
GO

-- 显示当前用户数据
PRINT '👥 当前用户数据：';
SELECT 
    id,
    username,
    email,
    is_admin,
    created_at,
    last_login
FROM [user];
GO

-- 显示当前文档数据
PRINT '📄 当前文档数据：';
SELECT 
    id,
    title,
    filename,
    original_filename,
    file_size,
    file_type,
    user_id,
    folder_id,
    created_at,
    updated_at
FROM document;
GO

PRINT '🎉 数据库表结构更新完成！';
PRINT '📝 更新内容：';
PRINT '   1. 添加last_login字段到user表';
PRINT '   2. 添加original_filename字段到document表';
PRINT '   3. 更新现有数据的默认值';
PRINT '   4. 显示表结构和数据';
GO


