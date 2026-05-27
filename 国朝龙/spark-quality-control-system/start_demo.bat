@echo off
chcp 65001 >nul

echo ========================================
echo 金融市场舆情与投资风险分析系统
echo 一键启动脚本 (Demo模式)
echo ========================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未安装Python。请先安装Python 3.8或更高版本。
    pause
    exit /b 1
)

echo [√] Python已安装

:: 检查虚拟环境是否存在
if not exist "venv" (
    echo [信息] 创建虚拟环境...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [错误] 创建虚拟环境失败。
        pause
        exit /b 1
    )
    echo [√] 虚拟环境创建成功
)

:: 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate

:: 检查依赖是否已安装
pip show flask >nul 2>&1
if %errorlevel% neq 0 (
    echo [信息] 安装项目依赖...
    pip install --upgrade pip >nul 2>&1
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [错误] 安装依赖失败。
        pause
        exit /b 1
    )
    echo [√] 依赖安装成功
) else (
    echo [√] 依赖已安装
)

:: 创建数据目录
if not exist "data\warehouse" mkdir data\warehouse
if not exist "data\exports" mkdir data\exports
if not exist "data\hdfs_local" mkdir data\hdfs_local
if not exist "logs" mkdir logs

echo.
echo ========================================
echo 启动系统 (Demo模式)
echo ========================================
echo.
echo 生成模拟数据并启动服务...
echo.
echo 访问地址:
echo   - 主页面: http://localhost:8080
echo   - API接口: http://localhost:8000/api/health
echo.
echo 按 Ctrl+C 停止服务
echo ========================================
echo.

python main.py --mode demo --generate-data

pause