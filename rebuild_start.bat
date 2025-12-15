@echo off
chcp 65001 >nul
echo ========================================
echo    在线文档管理系统 - 重新构建启动
echo ========================================
echo.

cd /d "%~dp0"

echo 🛑 停止现有服务...
taskkill /f /im python.exe >nul 2>&1
timeout /t 2 >nul

echo 🔨 强制重新构建前端...
cd frontend
echo 正在重新构建React应用...
npm run build
if %errorlevel% neq 0 (
    echo ❌ 前端构建失败
    pause
    exit /b 1
)
cd ..
echo ✅ 前端重新构建完成

echo 🔒 启动统一服务...
cd backend
call venv\Scripts\activate
start "统一服务" cmd /k "python app.py"
cd ..

echo.
echo ✅ 服务启动完成！
echo.
echo 🌐 访问地址:
echo    - HTTP:  http://localhost:5000
echo    - HTTPS: https://localhost:8443
echo    - 局域网HTTP:  http://[本机IP]:5000
echo    - 局域网HTTPS: https://[本机IP]:8443
echo.
echo 💡 提示:
echo    - 前端已强制重新构建
echo    - 适用于前端代码修改后的启动
echo.
echo 按任意键退出...
pause >nul
