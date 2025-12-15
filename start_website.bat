@echo off
chcp 65001 >nul
echo ========================================
echo    在线文档管理系统 - 完整启动脚本
echo ========================================
echo.

cd /d "%~dp0"

echo 🔍 检查系统环境...
echo.

echo 📋 系统信息:
echo    - 项目路径: %CD%
echo    - 系统时间: %DATE% %TIME%
echo.

echo 🛑 停止现有服务...
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1
timeout /t 2 >nul

echo 🔍 检查管理员权限...
net session >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 管理员权限确认 - 将启动HTTP和HTTPS双协议服务
    set ADMIN_MODE=1
) else (
    echo ⚠️  普通用户权限 - 将启动HTTP服务
    set ADMIN_MODE=0
)

echo.
echo 🔧 检查依赖环境...

echo 📦 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python未安装或未添加到PATH
    echo 请安装Python 3.8+并添加到系统PATH
    pause
    exit /b 1
)
echo ✅ Python环境正常

echo 📦 检查Node.js环境...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js未安装或未添加到PATH
    echo 请安装Node.js 16+并添加到系统PATH
    pause
    exit /b 1
)
echo ✅ Node.js环境正常

echo 📦 检查前端依赖...
if not exist "frontend\node_modules" (
    echo ⚠️  前端依赖未安装，正在安装...
    cd frontend
    npm install
    if %errorlevel% neq 0 (
        echo ❌ 前端依赖安装失败
        pause
        exit /b 1
    )
    cd ..
    echo ✅ 前端依赖安装完成
) else (
    echo ✅ 前端依赖已存在
)

echo 📦 检查后端依赖...
if not exist "backend\venv" (
    echo ⚠️  后端虚拟环境未创建，正在创建...
    cd backend
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ❌ 后端依赖安装失败
        pause
        exit /b 1
    )
    cd ..
    echo ✅ 后端依赖创建完成
) else (
    echo ✅ 后端虚拟环境已存在
)

echo.
echo 🚀 启动服务...

echo 🔨 检查前端构建文件...
if not exist "frontend\build\index.html" (
    echo ⚠️  前端构建文件不存在，正在构建...
    cd frontend
    echo 正在构建React应用...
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

echo 🔒 启动后端服务 (包含前端静态文件)...
cd backend
call venv\Scripts\activate
start "后端服务" cmd /k "python app.py"
cd ..

echo.
echo ✅ 服务启动完成！
echo.

if %ADMIN_MODE%==1 (
    echo 🌐 访问地址 (双协议支持):
    echo    - HTTP:  http://localhost:5000
    echo    - HTTPS: https://localhost:8443
    echo    - 局域网HTTP:  http://[本机IP]:5000
    echo    - 局域网HTTPS: https://[本机IP]:8443
    echo.
    echo ⚠️  HTTPS证书警告处理:
    echo    浏览器会显示证书不受信任警告
    echo    请点击"高级" → "继续访问"
) else (
    echo 🌐 访问地址 (HTTP):
    echo    - 本地: http://localhost:5000
    echo    - 局域网: http://[本机IP]:5000
)

echo.
echo 📋 服务管理:
echo    - 停止服务: 关闭对应的命令行窗口
echo    - 查看日志: 查看命令行窗口输出
echo    - 重启服务: 重新运行此脚本
echo.

echo 🎯 默认账户:
echo    - 管理员: admin / admin123
echo    - 普通用户: user / user123
echo.

echo 💡 提示:
echo    - 前端已构建为静态文件，由后端统一提供服务
echo    - 如果端口被占用，请检查是否有其他服务在运行
echo    - 局域网访问请使用本机IP地址
echo    - 前端和后端现在通过同一个端口访问
echo.

echo 按任意键退出启动脚本...
pause >nul
