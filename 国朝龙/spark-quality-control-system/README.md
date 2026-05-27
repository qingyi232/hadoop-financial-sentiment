# 金融市场舆情与投资风险分析系统

## 项目简介

基于Hadoop生态系统的金融市场舆情与投资风险分析系统，通过多源数据采集、舆情分析、风险评估等功能，为投资者提供全面的金融市场分析和风险预警服务。

## 🚀 快速开始

### 一键启动（推荐）

**Windows用户：**
```bash
# 双击运行
start_demo.bat
```

**Docker部署：**
```bash
# 双击运行
docker-start.bat
```

启动后访问：
- 主页面: http://localhost:8080
- API接口: http://localhost:8000/api/health

## ✨ 新增功能

### HDFS集成
- 支持真实HDFS分布式存储
- 自动降级到本地文件系统（无需Hadoop环境也可运行）
- 实现文件：[hdfs/hdfs_client.py](hdfs/hdfs_client.py)

### 报告导出功能
- 支持导出PDF格式报告
- 支持导出Excel格式报告
- 实现文件：[export/report_exporter.py](export/report_exporter.py)

### Docker一键部署
- 提供Dockerfile和docker-compose.yml
- 支持基础模式（仅应用）和完整模式（包含Hadoop集群）
- 配置文件：[Dockerfile](Dockerfile), [docker-compose.yml](docker-compose.yml)

## 系统架构

### 1. 多源数据采集模块 (负责人：张燚)
- **功能**：从多个数据源（社交媒体、新闻等）采集金融市场相关数据
- **技术**：Kafka、Flume
- **实现文件**：
  - [data_collection/data_collector.py](data_collection/data_collector.py)

### 2. 数据预处理与存储模块 (负责人：张燚)
- **功能**：对采集到的原始数据进行清洗、去重、格式化处理
- **技术**：Hadoop、HDFS
- **实现文件**：
  - [data_preprocessing/data_processor.py](data_preprocessing/data_processor.py)

### 3. 舆情分析引擎核心模块 (负责人：徐峥)
- **功能**：对社交媒体和新闻数据进行情感分析和舆情趋势预测
- **技术**：机器学习、自然语言处理
- **实现文件**：
  - [sentiment_analysis/sentiment_analyzer.py](sentiment_analysis/sentiment_analyzer.py)

### 4. 金融风险指标计算模块 (负责人：徐峥)
- **功能**：计算金融市场的各类风险指标（市场风险、信用风险等）
- **技术**：VaR模型、波动率计算
- **实现文件**：
  - [risk_calculation/risk_calculator.py](risk_calculation/risk_calculator.py)

### 5. 数据仓库与OLAP分析模块 (负责人：毛祺翔)
- **功能**：设计数据仓库，存储历史和实时数据，支持多维度查询分析
- **技术**：SQLite、OLAP
- **实现文件**：
  - [warehouse/warehouse_manager.py](warehouse/warehouse_manager.py)

### 6. 实时处理与预警模块 (负责人：毛祺翔)
- **功能**：实时监控金融市场数据，快速识别异常波动并提供风险预警
- **技术**：实时流处理
- **实现文件**：
  - [realtime_processing/realtime_processor.py](realtime_processing/realtime_processor.py)

### 7. 可视化与前端展示模块 (负责人：裴毅博)
- **功能**：通过图表、仪表盘等方式将舆情和风险分析结果可视化展示
- **技术**：Flask、Chart.js、HTML/CSS/JavaScript
- **实现文件**：
  - [visualization/visualization_server.py](visualization/visualization_server.py)
  - [templates/](templates/) - 前端页面
  - [static/](static/) - 静态资源

### 8. 系统协调与API接口模块 (负责人：裴毅博)
- **功能**：确保各模块之间的数据协调流畅，提供标准化API接口
- **技术**：Flask、RESTful API
- **实现文件**：
  - [api/api_server.py](api/api_server.py)

## 环境要求

### 软件依赖
- Python 3.8+
- Kafka 2.8+
- Hadoop 3.3+ (可选，用于生产环境)

### Python依赖包
```
flask==2.3.0
flask-cors==4.0.0
kafka-python==2.0.2
confluent-kafka==2.2.0
numpy==1.24.3
pandas==2.0.3
plotly==5.15.0
python-dateutil==2.8.2
pyyaml==6.0.1
requests==2.31.0
scikit-learn==1.3.0
scipy==1.11.1
```

## 安装部署

### 1. 克隆项目
```bash
cd spark-quality-control-system
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 环境检查
```bash
python scripts/install_check.py
```

### 4. 生成示例数据（可选）
```bash
python scripts/generate_sample_data.py
```

### 5. 启动系统

#### Windows
```bash
start.bat
```

#### Linux/Mac
```bash
chmod +x start.sh
./start.sh
```

或直接运行：
```bash
python main.py
```

### 6. 访问系统

启动成功后，可以通过以下地址访问：

- 主页（仪表盘）：http://localhost:8080/
- 舆情分析：http://localhost:8080/sentiment
- 风险评估：http://localhost:8080/risk
- 实时监控：http://localhost:8080/realtime
- API文档：http://localhost:8000/api/health

## 配置说明

系统配置文件位于 [config/config.yaml](config/config.yaml)，主要配置项包括：

### Kafka配置
```yaml
kafka:
  bootstrap_servers: localhost:9092
  topics:
    social_media: social_media_data
    news: news_data
    market_data: market_data
```

### HDFS配置
```yaml
hdfs:
  namenode: localhost:9000
  base_path: /financial_sentiment
```

### API服务配置
```yaml
api:
  host: 0.0.0.0
  port: 8000
```

### 可视化服务配置
```yaml
visualization:
  host: 0.0.0.0
  port: 8080
```

## API接口文档

### 健康检查
```
GET /api/health
```

### 情感分析
```
POST /api/sentiment/analyze
Content-Type: application/json

{
  "text": "股票市场今天表现良好"
}
```

### 获取舆情报告
```
GET /api/sentiment/report?start_date=2026-01-01&end_date=2026-01-07
```

### 计算风险指标
```
POST /api/risk/calculate
Content-Type: application/json

{
  "stock_code": "000001"
}
```

### 获取市场数据
```
GET /api/market/data?stock_code=000001&limit=100
```

### 获取实时数据
```
GET /api/realtime/data?stock_code=000001
```

### 获取预警信息
```
GET /api/realtime/alerts?limit=10
```

## 项目结构

```
spark-quality-control-system/
├── main.py                          # 主程序入口
├── requirements.txt                 # Python依赖包
├── start.sh / start.bat            # 启动脚本
├── stop.sh / stop.bat              # 停止脚本
├── config/                         # 配置文件目录
│   ├── config.yaml                 # 主配置文件
│   └── config_manager.py           # 配置管理器
├── data_collection/                # 数据采集模块
│   └── data_collector.py           # 数据采集器
├── data_preprocessing/             # 数据预处理模块
│   └── data_processor.py           # 数据处理器
├── sentiment_analysis/            # 舆情分析模块
│   └── sentiment_analyzer.py      # 情感分析器
├── risk_calculation/              # 风险计算模块
│   └── risk_calculator.py         # 风险计算器
├── warehouse/                     # 数据仓库模块
│   └── warehouse_manager.py       # 仓库管理器
├── realtime_processing/            # 实时处理模块
│   └── realtime_processor.py       # 实时处理器
├── visualization/                 # 可视化模块
│   └── visualization_server.py     # 可视化服务器
├── api/                           # API接口模块
│   └── api_server.py              # API服务器
├── templates/                     # 前端模板
│   ├── index.html                 # 主页
│   ├── sentiment.html             # 舆情分析页
│   ├── risk.html                  # 风险评估页
│   └── realtime.html              # 实时监控页
├── static/                        # 静态资源
│   ├── css/
│   │   └── style.css              # 样式文件
│   └── js/
│       ├── dashboard.js           # 仪表盘脚本
│       ├── sentiment.js           # 舆情分析脚本
│       ├── risk.js                # 风险评估脚本
│       └── realtime.js            # 实时监控脚本
├── scripts/                       # 工具脚本
│   ├── install_check.py           # 安装检查
│   └── generate_sample_data.py   # 生成示例数据
├── data/                          # 数据目录
│   ├── social_media/              # 社交媒体数据
│   ├── news/                      # 新闻数据
│   ├── market/                    # 市场数据
│   ├── sentiment_analysis/        # 情感分析结果
│   ├── reports/                   # 分析报告
│   ├── alerts/                    # 预警信息
│   └── warehouse/                 # 数据仓库
└── logs/                          # 日志目录
```

## 使用说明

### 1. 系统启动
运行启动脚本后，系统会自动启动所有模块：
- 数据采集模块：持续从数据源采集数据
- 数据预处理模块：清洗和格式化数据
- 舆情分析模块：分析文本情感
- 风险计算模块：计算风险指标
- 数据仓库模块：存储和管理数据
- 实时处理模块：监控和预警
- 可视化服务：提供Web界面
- API服务：提供RESTful接口

### 2. 数据采集
系统会自动从以下数据源采集数据：
- 社交媒体（微博、微信等）
- 新闻网站
- 市场数据（股票行情等）

### 3. 舆情分析
- 访问舆情分析页面查看情绪分布和趋势
- 使用情感分析工具分析自定义文本
- 查看不同平台的舆情对比

### 4. 风险评估
- 查看整体风险等级
- 分析个股风险指标
- 监控风险预警信息

### 5. 实时监控
- 查看实时行情
- 监控异常波动
- 接收实时预警

## 停止系统

### Windows
```bash
stop.bat
```

### Linux/Mac
```bash
chmod +x stop.sh
./stop.sh
```

## 故障排查

### Kafka连接失败
确保Kafka服务已启动：
```bash
# 检查Kafka状态
jps | grep Kafka

# 启动Kafka
bin/kafka-server-start.sh config/server.properties
```

### 端口被占用
修改配置文件中的端口号：
```yaml
api:
  port: 8001  # 修改为其他端口

visualization:
  port: 8081  # 修改为其他端口
```

### 数据目录权限问题
确保数据目录有写入权限：
```bash
chmod -R 755 data/
```

## 开发团队

- **张燚**：多源数据采集模块、数据预处理与存储模块
- **徐峥**：舆情分析引擎核心模块、金融风险指标计算模块
- **毛祺翔**：数据仓库与OLAP分析模块、实时处理与预警模块
- **裴毅博**：可视化与前端展示模块、系统协调与API接口模块

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，请联系开发团队。
