# 启动开发环境：MySQL(3306) + 后端(8000)
# 双击「启动项目.bat」即可，或在本目录运行：powershell -ExecutionPolicy Bypass -File scripts\start_dev.ps1
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')

$MYSQL_HOME = 'E:\MySQL\mysql-8.0.25-winx64'
$MYSQLD     = Join-Path $MYSQL_HOME 'bin\mysqld.exe'
$MYSQLADMIN = Join-Path $MYSQL_HOME 'bin\mysqladmin.exe'
$MYSQL      = Join-Path $MYSQL_HOME 'bin\mysql.exe'
$MY_INI     = Join-Path $MYSQL_HOME 'my.ini'

function Test-Port([int]$p) {
    return [bool](Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue)
}

# ---------- 1) MySQL ----------
Write-Host '[1/3] 检查 MySQL (3306) ...' -ForegroundColor Cyan
if (-not (Test-Port 3306)) {
    if (-not (Test-Path $MYSQLD)) { throw "找不到 mysqld：$MYSQLD" }
    Write-Host '      MySQL 未运行，正在启动（便携版，无需管理员）...' -ForegroundColor Yellow
    Start-Process -FilePath $MYSQLD -ArgumentList @("--defaults-file=$MY_INI") -WindowStyle Hidden
}
# 端口通了不代表能连，再等 mysqladmin ping
$env:MYSQL_PWD = '123456'
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Seconds 1
    if ((Test-Port 3306) -and (& $MYSQLADMIN -u root -h 127.0.0.1 ping 2>$null) -match 'alive') { $ok = $true; break }
}
if (-not $ok) {
    Write-Host '      MySQL 40 秒内没有就绪，请查看 E:\MySQL\mysql-8.0.25-winx64\data\mysql-error.log' -ForegroundColor Red
    Read-Host '按回车退出'
    exit 1
}
Write-Host '      MySQL 已就绪' -ForegroundColor Green

# ---------- 2) 数据库自检 ----------
Write-Host '[2/3] 检查数据库 customer_enable ...' -ForegroundColor Cyan
$cnt = & $MYSQL -u root -h 127.0.0.1 -N -e "select count(*) from information_schema.tables where table_schema='customer_enable'" 2>$null
if (-not $cnt -or [int]$cnt -lt 10) {
    Write-Host "      数据库表不足（当前 $cnt 张），请先执行 scripts/init_db.py" -ForegroundColor Yellow
} else {
    Write-Host "      customer_enable 共 $cnt 张表，数据正常" -ForegroundColor Green
}

# ---------- 3) 后端 ----------
Write-Host '[3/3] 启动后端 http://127.0.0.1:8000 ...' -ForegroundColor Cyan
if (Test-Port 8000) {
    Write-Host '      8000 端口已在运行，直接复用' -ForegroundColor Yellow
} else {
    Start-Process -FilePath (Join-Path $PWD '.venv\Scripts\python.exe') `
        -ArgumentList @('-m','uvicorn','backend.app.main:app','--host','127.0.0.1','--port','8000') `
        -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $env:TEMP 'uvicorn.out.log') `
        -RedirectStandardError  (Join-Path $env:TEMP 'uvicorn.err.log')
}
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Seconds 1
    try {
        $h = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/health' -TimeoutSec 2
        if ($h.status) { $ok = $true; break }
    } catch { }
}
if ($ok) {
    Write-Host ''
    Write-Host '  已就绪，打开下面地址（Ctrl+F5 强刷）：' -ForegroundColor Green
    Write-Host '     门户 / 登录      http://127.0.0.1:8000/'
    Write-Host '     工作者工作台     http://127.0.0.1:8000/app      boss01 / Demo@123'
    Write-Host '     顾客客户中心     http://127.0.0.1:8000/client   client01 / Demo@123'
    Write-Host '     需求广场         http://127.0.0.1:8000/wall'
    Write-Host '     接口文档         http://127.0.0.1:8000/docs'
    Write-Host ''
    Start-Process 'http://127.0.0.1:8000/'
} else {
    Write-Host '  后端未启动，请查看 %TEMP%\uvicorn.err.log' -ForegroundColor Red
}
