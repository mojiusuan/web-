# 测试数据库连接的脚本
import pyodbc
import os
from dotenv import load_dotenv

load_dotenv('config.env')

def test_database_connection():
    try:
        # 从环境变量获取数据库连接信息
        server = 'localhost'
        database = 'document_system'
        username = 'sa'
        password = 'abc123'
        driver = 'ODBC Driver 17 for SQL Server'
        
        # 构建连接字符串
        connection_string = f'DRIVER={{{driver}}};SERVER={server};DATABASE={database};UID={username};PWD={password};'
        
        # 尝试连接
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        
        # 测试查询
        cursor.execute("SELECT COUNT(*) FROM [user]")
        user_count = cursor.fetchone()[0]
        
        print(f"✅ 数据库连接成功！")
        print(f"📊 用户表中有 {user_count} 条记录")
        
        # 检查默认管理员用户
        cursor.execute("SELECT username, is_admin FROM [user] WHERE username = 'admin'")
        admin_user = cursor.fetchone()
        
        if admin_user:
            print(f"👤 默认管理员用户已创建：{admin_user[0]} (管理员: {'是' if admin_user[1] else '否'})")
        else:
            print("⚠️  未找到默认管理员用户")
        
        # 检查所有表
        cursor.execute("""
            SELECT TABLE_NAME 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
        """)
        tables = cursor.fetchall()
        
        print(f"📋 数据库中的表：")
        for table in tables:
            print(f"   - {table[0]}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库连接失败：{str(e)}")
        print("\n🔧 可能的解决方案：")
        print("1. 确保SQL Server服务正在运行")
        print("2. 检查数据库 'document_system' 是否存在")
        print("3. 确认ODBC Driver 17 for SQL Server已安装")
        print("4. 验证用户名和密码是否正确")
        print("5. 确保SQL Server允许SQL Server身份验证")
        return False

if __name__ == "__main__":
    test_database_connection()