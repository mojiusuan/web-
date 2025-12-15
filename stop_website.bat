@echo off
chcp 65001 >nul
echo ========================================
echo    在线文档管理系统 - 停止服务脚本
echo ========================================
echo.

echo 🛑 正在停止所有服务...

echo 📦 停止Python服务...
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im python3.exe >nul 2>&1
taskkill /f /im python3.12.exe >nul 2>&1

echo 📦 停止Node.js服务...
taskkill /f /im node.exe >nul 2>&1

echo 📦 停止相关命令行窗口...
taskkill /f /fi "WINDOWTITLE eq 后端服务*" >nul 2>&1
taskkill /f /fi "WINDOWTITLE eq 前端服务*" >nul 2>&1

echo ✅ 所有服务已停止
echo.

echo 📋 端口状态检查:
netstat -an | findstr ":3000\|:5000\|:443" >nul 2>&1
if %errorlevel% equ 0 (
    echo ⚠️  部分端口仍在使用中，请检查是否有其他服务占用
    netstat -an | findstr ":3000\|:5000\|:443"
) else (
    echo ✅ 所有端口已释放
)

echo.
echo 按任意键退出...
pause >nul
