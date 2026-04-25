# 易经金钱卦 - 后端服务启动脚本
# 使用方法：在 PowerShell 中运行 .\start.ps1

$ErrorActionPreference = "Stop"

# 设置控制台编码为 UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   易经金钱卦 - 后端服务启动器" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Python 是否安装
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[✓] $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[✗] 未检测到 Python，请先安装 Python 3.x" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}

# 检查依赖是否安装
Write-Host "`n[信息] 检查 Python 依赖..." -ForegroundColor Yellow
try {
    python -c "import flask" 2>$null
    python -c "import dashscope" 2>$null
    python -c "import dotenv" 2>$null
    Write-Host "[✓] 依赖检查通过" -ForegroundColor Green
} catch {
    Write-Host "[!] 部分依赖可能未安装，正在安装..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

# 设置环境变量
$env:DASHSCOPE_API_KEY = Get-Content .env | Select-String "DASHSCOPE_API_KEY" | ForEach-Object { $_.ToString().Split('=')[1] }
Write-Host "`n[信息] API Key 已加载" -ForegroundColor Green

# 启动服务
Write-Host "`n[信息] 正在启动 Flask 服务..." -ForegroundColor Cyan
Write-Host "[信息] 服务地址：http://localhost:5000" -ForegroundColor Cyan
Write-Host "[提示] 请在浏览器访问 http://localhost:5000" -ForegroundColor Yellow
Write-Host "[提示] 按 Ctrl+C 可停止服务`n" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 启动 Flask 服务
python -u server.py

# 服务停止后
Write-Host "`n[信息] 服务已停止" -ForegroundColor Yellow
Read-Host "按回车键退出"
