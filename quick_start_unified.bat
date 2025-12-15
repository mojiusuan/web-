@echo off
chcp 65001 >nul
echo ========================================
echo    在线文档管理系统 - 快速启动
echo ========================================
echo.

cd /d "%~dp0"

echo 🛑 停止现有服务...
taskkill /f /im python.exe >nul 2>&1
timeout /t 2 >nul

echo 🔨 检查前端构建文件...
if not exist "frontend\build\index.html" (
    echo ⚠️  前端构建文件不存在，正在构建...
    cd frontend
    npm run build
    if %errorlevel% neq 0 (
        echo ❌ 前端构建失败
        pause
        exit /b 1
    )
    cd ..
    echo ✅ 前端构建完成
) else (
    echo ✅ 前端构建文件已存在，跳过构建
)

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
echo    - 前端和后端现在通过同一个端口访问
echo    - 首次访问或修改前端代码后需要重新构建
echo    - 使用 stop_website.bat 停止服务
echo.
echo 按任意键退出...
pause >nul
