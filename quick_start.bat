@echo off
chcp 65001 >nul
echo ========================================
echo    在线文档管理系统 - 快速启动
echo ========================================
echo.

cd /d "%~dp0"

echo 🛑 停止现有服务...
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1
timeout /t 2 >nul

echo 🚀 快速启动服务...

echo 🔒 启动后端服务...
cd backend
call venv\Scripts\activate
start "后端服务" cmd /k "python app.py"
cd ..

echo ⏳ 等待后端启动...
timeout /t 3 >nul

echo 🌐 启动前端服务...
cd frontend
start "前端服务" cmd /k "npm start"
cd ..

echo.
echo ✅ 服务启动完成！
echo 🌐 访问地址: http://localhost:3000
echo 📋 默认账户: admin / admin123
echo.
echo 按任意键退出...
pause >nul
