# 金融市场舆情与投资风险分析系统 - 操作指南

## 1. 环境配置

### 1.1 软件依赖

| 软件/库 | 版本要求 | 用途 | 安装命令 |
|---------|---------|------|----------|
| Python | 3.8+ | 运行环境 | 官网下载安装 |
| Kafka | 2.8+ | 消息队列 | 官网下载安装 |
| Hadoop | 3.3+ (可选) | 大数据处理 | 官网下载安装 |

### 1.2 Python依赖包

```bash
# 安装所有依赖
pip install -r requirements.txt
```

requirements.txt内容：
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

### 1.3 环境检查

```bash
# 检查Python版本
python --version

# 检查依赖安装情况
python -m pip list | grep -E "flask|kafka|numpy|pandas"
```

## 2. 项目安装

### 2.1 克隆项目

```bash
cd /path/to/your/workspace
# 进入项目目录
cd spark-quality-control-system
```

### 2.2 生成示例数据（可选）

```bash
python scripts/generate_sample_data.py
```

## 3. 系统启动

### 3.1 启动方式

#### Windows
```bash
start.bat
```

#### Linux/Mac
```bash
chmod +x start.sh
./start.sh
```

#### 直接运行（推荐）
```bash
python main.py
```

### 3.2 启动验证

启动成功后，会看到类似日志：
```
2026-01-06 08:37:13,058 - visualization.visualization_server - INFO - 可视化服务器启动成功: http://0.0.0.0:8080
2026-01-06 08:37:13,059 - api.api_server - INFO - API服务器启动成功: http://0.0.0.0:8000
2026-01-06 08:37:13,059 - __main__ - INFO - 系统启动成功
```

## 4. 系统访问

### 4.1 Web界面访问

| 功能 | 访问地址 |
|------|----------|
| 系统仪表盘 | http://localhost:8080/ |
| 舆情监控中心 | http://localhost:8080/sentiment |
| 风险分析视图 | http://localhost:8080/risk |
| 预警管理 | http://localhost:8080/alerts |
| 分析报告 | http://localhost:8080/reports |

### 4.2 API接口访问

| API名称 | 访问地址 | 方法 |
|---------|----------|------|
| 健康检查 | http://localhost:8000/api/health | GET |
| 舆情报告 | http://localhost:8000/api/sentiment/report | GET |
| 风险计算 | http://localhost:8000/api/risk/calculate | POST |
| 实时数据 | http://localhost:8000/api/realtime/data | GET |
| 预警信息 | http://localhost:8000/api/realtime/alerts | GET |

## 5. 功能使用

### 5.1 系统仪表盘

- 查看今日舆情总数、市场风险指数等关键指标
- 浏览风险趋势和舆情情感分布
- 查看实时预警和热点股票排行

### 5.2 舆情监控中心

#### 5.2.1 筛选功能

1. 选择股票：从下拉菜单选择特定股票或查看全部
2. 时间范围：选择今天、最近7天、最近30天或最近3个月
3. 来源筛选：选择新闻资讯、社交媒体、论坛讨论或研究报告
4. 情感类型：选择正面、负面或中性
5. 点击「应用筛选」按钮查看结果

#### 5.2.2 数据分析

- **情感趋势图**：查看不同情感类型的数量变化趋势
- **热点词云**：查看高频关键词，点击关键词可进一步筛选
- **情感强度分布**：查看不同情感强度的分布情况
- **舆情列表**：查看详细舆情信息，支持按时间、情感或分数排序

### 5.3 风险分析视图

#### 5.3.1 单股票风险分析

- 查看综合风险评分和各项风险指标
- 分析风险雷达图，了解多维度风险分布
- 查看风险趋势变化
- 分析风险构成和行业风险传导

#### 5.3.2 多股票对比

- 选择最多5支股票进行风险对比
- 查看风险等级对比和相关性矩阵

### 5.4 预警管理

- 查看不同级别的预警数量
- 查看预警处理状态统计
- 处理预警：点击「处理」按钮标记为已处理
- 忽略预警：点击「忽略」按钮标记为已忽略

### 5.5 分析报告

- 查看历史分析报告
- 生成新的分析报告
- 下载报告为PDF格式

## 6. 系统停止

### 6.1 停止方式

#### Windows
```bash
stop.bat
```

#### Linux/Mac
```bash
./stop.sh
```

#### 直接停止

在启动终端中按 `Ctrl + C` 停止系统

## 7. 常见问题排查

### 7.1 Kafka连接失败

**症状**：系统启动时出现Kafka连接错误

**解决方法**：
```bash
# 检查Kafka服务状态
jps | grep Kafka

# 启动Kafka服务
bin/kafka-server-start.sh config/server.properties
```

### 7.2 端口被占用

**症状**：启动时提示端口已被占用

**解决方法**：
修改 `config/config.yaml` 文件中的端口配置：
```yaml
api:
  port: 8001  # 修改为其他端口

visualization:
  port: 8081  # 修改为其他端口
```

### 7.3 数据目录权限问题

**症状**：启动时提示无法写入数据

**解决方法**：
```bash
# Linux/Mac
chmod -R 755 data/

# Windows
# 在文件属性中设置写入权限
```

## 8. 系统维护

### 8.1 数据清理

定期清理旧数据，避免占用过多磁盘空间：
```bash
# 删除30天前的数据
python scripts/clean_old_data.py --days 30
```

### 8.2 日志查看

查看系统日志，了解系统运行状态：
```bash
# 查看最新日志
tail -f logs/system.log

# 查看错误日志
grep -i error logs/system.log
```

## 9. 联系支持

如遇其他问题，请联系开发团队：
- 技术支持邮箱：support@example.com
- 项目GitHub：https://github.com/example/financial-sentiment-risk-analysis
