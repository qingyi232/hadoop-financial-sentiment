# 金融市场舆情与投资风险分析系统

## 项目介绍
金融市场舆情与投资风险分析系统是一个集舆情数据采集、情感分析、风险计算和可视化于一体的综合性分析平台。

## 功能特性
- 舆情数据采集与处理
- 情感分析与评分
- 风险指标计算
- 实时数据处理
- 可视化仪表盘

## 快速部署

### 系统要求
- Python 3.8+（已安装并配置环境变量）
- Windows操作系统

### 部署步骤

1. **下载项目**
   将项目文件解压到本地目录。

2. **运行简化部署脚本**
   双击运行项目根目录下的 `start_demo.bat` 文件，脚本会自动完成：
   - 检查Python环境
   - 创建虚拟环境
   - 安装项目依赖
   - 生成模拟数据
   - 启动系统（Demo模式）

3. **访问系统**
   - 可视化界面：在浏览器中输入 `http://localhost:8080`
   - API服务：系统启动后会在后台运行API服务，端口为8000

## 使用说明

### 启动方式

1. **使用简化部署脚本（推荐）**
   ```
   双击运行 start_demo.bat
   ```

2. **手动启动**
   ```bash
   # 创建并激活虚拟环境
   python -m venv venv
   venv\Scripts\activate
   
   # 安装依赖
   pip install -r requirements.txt
   
   # 启动Demo模式
   python main.py --mode demo --generate-data
   ```

### 启动参数

- `--mode demo`：启动Demo模式，只启动核心功能
- `--generate-data`：生成模拟数据（仅用于Demo模式）
- `--mode full`：启动完整版，包含所有功能模块

## 系统架构

### Demo模式
- 仅启动核心功能模块
- 使用SQLite数据库存储数据
- 不依赖外部服务（如Kafka、MySQL、HDFS等）
- 自动生成模拟数据

### 完整版
- 启动所有功能模块
- 支持Kafka数据采集
- 支持MySQL数据库
- 支持HDFS数据存储

## 数据库说明

### Demo模式
- 使用SQLite数据库，文件位于 `data/warehouse/financial_sentiment.db`
- 包含7个表：stock_info、stock_daily、sentiment_data、risk_indicators、alert_records、hot_events、reports

### 完整版
- 支持MySQL数据库，配置文件：`config/config.yaml`
- 数据库名：`financial_sentiment`

## 常见问题

### 1. 启动脚本报错：未安装Python
   - 解决方案：下载并安装Python 3.8+，并添加到环境变量

### 2. 依赖安装失败
   - 解决方案：检查网络连接，尝试手动安装：
     ```bash
     pip install -r requirements.txt
     ```

### 3. 端口被占用
   - 解决方案：修改配置文件 `config/config.yaml` 中的端口设置

## 开发说明

### 项目结构
```
spark-quality-control-system/
├── api/                 # API服务
├── config/              # 配置管理
├── data/                # 数据目录
├── data_collection/     # 数据采集模块
├── data_preprocessing/  # 数据预处理模块
├── sentiment_analysis/  # 情感分析模块
├── risk_calculation/    # 风险计算模块
├── warehouse/           # 数据仓库模块
├── visualization/       # 可视化模块
├── requirements.txt     # 依赖列表
├── start_demo.bat       # 简化部署脚本
└── main.py              # 系统入口
```

## 联系方式

如有问题，请联系项目开发团队。