@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo    易经金钱卦 - 后端服务启动器
echo ========================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.x
    pause
    exit /b 1
)

echo [信息] 正在启动 Flask 服务...
echo [信息] 服务地址：http://localhost:5000
echo [提示] 请在浏览器访问 http://localhost:5000
echo.
echo [提示] 按 Ctrl+C 可停止服务
echo ========================================
echo.

REM 启动服务
python server.py

pause
