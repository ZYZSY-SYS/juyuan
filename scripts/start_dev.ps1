# 启动后端（8000）—— 双击或右键“使用 PowerShell 运行”
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot\..

Write-Host "[1/2] 检查 MySQL ..." -ForegroundColor Cyan
if (-not (Get-Process mysqld -ErrorAction SilentlyContinue)) {
    Write-Host "      MySQL 没启动，正在拉起（免安装版）..." -ForegroundColor Yellow
    Start-Process -FilePath 'E:\MySQL\mysql-8.0.25-winx64\bin\mysqld.exe' `
        -ArgumentList '--defaults-file=E:\MySQL\mysql-8.0.25-winx64\my.ini' -WindowStyle Hidden
    Start-Sleep -Seconds 5
}
Write-Host "[2/2] 启动后端 http://127.0.0.1:8000 ..." -ForegroundColor Cyan

& .\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
