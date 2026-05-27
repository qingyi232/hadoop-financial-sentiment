@echo off
chcp 65001 >nul
echo ========================================
echo 金融市场舆情与投资风险分析系统
echo ========================================
echo.
cd /d "%~dp0"

echo 请选择启动模式:
echo 1. 展示模式 (无需Kafka等外部依赖)
echo 2. 完整模式 (需要Kafka、MySQL等)
echo.
set /p mode="请输入选项 (1/2，默认1): "

if "%mode%"=="" set mode=1

if "%mode%"=="2" (
    echo.
    echo [信息] 启动完整模式...
    python main.py --mode full
) else (
    echo.
    echo [信息] 启动展示模式...
    echo [信息] 正在生成示例数据...
    python scripts/generate_sample_data.py
    echo.
    python main.py --mode demo
)

pause
