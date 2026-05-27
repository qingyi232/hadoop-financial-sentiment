@echo off
chcp 65001 >nul
echo ========================================
echo 金融市场舆情与投资风险分析系统
echo Docker一键启动脚本
echo ========================================
echo.

REM 检查Docker是否安装
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] Docker未安装或未启动，请先安装Docker Desktop
    echo 下载地址: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM 检查Docker Compose是否可用
docker compose version >nul 2>&1
if %errorlevel% neq 0 (
    docker-compose --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo [错误] Docker Compose未安装
        pause
        exit /b 1
    )
    set COMPOSE_CMD=docker-compose
) else (
    set COMPOSE_CMD=docker compose
)

echo [信息] Docker环境检查通过
echo.

REM 选择启动模式
echo 请选择启动模式:
echo 1. 基础模式 (仅启动应用，使用本地存储)
echo 2. 完整模式 (启动应用 + Hadoop集群)
echo.
set /p mode="请输入选项 (1/2，默认1): "

if "%mode%"=="" set mode=1

if "%mode%"=="2" (
    echo.
    echo [信息] 启动完整模式 (包含Hadoop集群)...
    %COMPOSE_CMD% --profile hadoop up -d --build
) else (
    echo.
    echo [信息] 启动基础模式...
    %COMPOSE_CMD% up -d --build
)

if %errorlevel% neq 0 (
    echo.
    echo [错误] 启动失败，请检查Docker日志
    pause
    exit /b 1
)

echo.
echo ========================================
echo 系统启动成功！
echo ========================================
echo.
echo 访问地址:
echo   - 主页面: http://localhost:8080
echo   - API接口: http://localhost:8000/api/health
if "%mode%"=="2" (
    echo   - Hadoop Web UI: http://localhost:9870
)
echo.
echo 查看日志: %COMPOSE_CMD% logs -f
echo 停止服务: %COMPOSE_CMD% down
echo.
pause
