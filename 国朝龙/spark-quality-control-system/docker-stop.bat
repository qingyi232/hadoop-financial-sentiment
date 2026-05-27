@echo off
chcp 65001 >nul
echo ========================================
echo 金融市场舆情与投资风险分析系统
echo Docker停止脚本
echo ========================================
echo.

REM 检查Docker Compose命令
docker compose version >nul 2>&1
if %errorlevel% neq 0 (
    set COMPOSE_CMD=docker-compose
) else (
    set COMPOSE_CMD=docker compose
)

echo [信息] 正在停止所有服务...
%COMPOSE_CMD% --profile hadoop down

echo.
echo [信息] 服务已停止
echo.
pause
