#!/bin/bash

echo "停止金融市场舆情与投资风险分析系统..."

pkill -f "python main.py"
pkill -f "flask run"

echo "系统已停止"
