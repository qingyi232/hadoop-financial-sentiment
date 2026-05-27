# Requirements Document

## Introduction

本项目是一个基于Hadoop生态系统的金融市场舆情与投资风险分析系统，作为大学本科课程设计作业。系统需要完善现有功能，包括：集成真正的Hadoop/HDFS数据存储、完善前端功能、实现导出文档功能，并提供Docker一键部署方案。

## Glossary

- **Financial_Sentiment_System**: 金融市场舆情与投资风险分析系统，用于采集、分析金融市场数据并提供风险预警
- **Hadoop**: Apache Hadoop分布式计算框架，用于大规模数据存储和处理
- **HDFS**: Hadoop Distributed File System，Hadoop分布式文件系统
- **OLAP**: Online Analytical Processing，联机分析处理，支持多维度数据分析
- **VaR**: Value at Risk，风险价值模型，用于计算金融风险指标
- **Sentiment_Analysis**: 舆情分析，对文本进行情感倾向分析
- **Docker**: 容器化部署平台，用于一键部署系统

## Requirements

### Requirement 1: Hadoop/HDFS集成

**User Story:** As a 系统管理员, I want 系统真正使用Hadoop/HDFS进行数据存储和处理, so that 系统符合课程设计要求并具备大数据处理能力。

#### Acceptance Criteria

1. WHEN 系统启动时 THEN Financial_Sentiment_System SHALL 连接到HDFS集群并验证连接状态
2. WHEN 数据采集模块采集到新数据时 THEN Financial_Sentiment_System SHALL 将原始数据存储到HDFS指定目录
3. WHEN 数据预处理模块处理数据时 THEN Financial_Sentiment_System SHALL 从HDFS读取原始数据并将处理结果写回HDFS
4. WHEN 用户查询历史数据时 THEN Financial_Sentiment_System SHALL 从HDFS读取数据并返回查询结果
5. IF HDFS连接失败 THEN Financial_Sentiment_System SHALL 记录错误日志并切换到本地存储模式

### Requirement 2: 前端功能完善

**User Story:** As a 金融分析师, I want 完整的前端功能界面, so that 我可以方便地查看和分析金融市场数据。

#### Acceptance Criteria

1. WHEN 用户访问仪表盘页面时 THEN Financial_Sentiment_System SHALL 显示实时KPI指标、风险趋势图和舆情分布图
2. WHEN 用户访问舆情监控页面时 THEN Financial_Sentiment_System SHALL 显示舆情趋势、情感分布和热点事件列表
3. WHEN 用户访问风险分析页面时 THEN Financial_Sentiment_System SHALL 显示风险指标、行业风险分布和高风险股票列表
4. WHEN 用户访问预警管理页面时 THEN Financial_Sentiment_System SHALL 显示预警列表并支持状态更新操作
5. WHEN 用户访问报告页面时 THEN Financial_Sentiment_System SHALL 显示报告列表并支持生成新报告

### Requirement 3: 导出文档功能

**User Story:** As a 金融分析师, I want 导出分析报告为PDF或Excel文件, so that 我可以保存和分享分析结果。

#### Acceptance Criteria

1. WHEN 用户点击导出PDF按钮时 THEN Financial_Sentiment_System SHALL 生成包含报告内容的PDF文件并触发下载
2. WHEN 用户点击导出Excel按钮时 THEN Financial_Sentiment_System SHALL 生成包含数据表格的Excel文件并触发下载
3. WHEN 导出报告时 THEN Financial_Sentiment_System SHALL 在文件中包含报告标题、日期、摘要和详细数据
4. IF 导出过程发生错误 THEN Financial_Sentiment_System SHALL 显示错误提示信息给用户

### Requirement 4: Docker一键部署

**User Story:** As a 系统管理员, I want 使用Docker一键部署整个系统, so that 我可以快速搭建和运行系统环境。

#### Acceptance Criteria

1. WHEN 用户执行docker-compose up命令时 THEN Financial_Sentiment_System SHALL 启动所有必要的服务容器
2. WHEN Docker容器启动时 THEN Financial_Sentiment_System SHALL 自动初始化数据库和生成示例数据
3. WHEN 所有容器启动完成时 THEN Financial_Sentiment_System SHALL 在8080端口提供Web访问服务
4. WHEN 用户执行docker-compose down命令时 THEN Financial_Sentiment_System SHALL 优雅地停止所有服务
5. WHERE 用户使用Windows系统时 THEN Financial_Sentiment_System SHALL 提供start.bat一键启动脚本

### Requirement 5: 数据仓库与OLAP分析

**User Story:** As a 金融分析师, I want 进行多维度数据分析, so that 我可以从不同角度理解市场数据。

#### Acceptance Criteria

1. WHEN 用户选择时间维度分析时 THEN Financial_Sentiment_System SHALL 按日期聚合数据并显示趋势图
2. WHEN 用户选择行业维度分析时 THEN Financial_Sentiment_System SHALL 按行业分类聚合数据并显示对比图
3. WHEN 用户选择股票维度分析时 THEN Financial_Sentiment_System SHALL 显示单只股票的详细分析数据
4. WHEN 用户进行钻取操作时 THEN Financial_Sentiment_System SHALL 展示更细粒度的数据详情

### Requirement 6: 实时处理与预警

**User Story:** As a 投资者, I want 接收实时风险预警, so that 我可以及时了解市场异常情况。

#### Acceptance Criteria

1. WHEN 市场数据出现异常波动时 THEN Financial_Sentiment_System SHALL 在5秒内生成预警记录
2. WHEN 新预警生成时 THEN Financial_Sentiment_System SHALL 在前端实时显示预警通知
3. WHEN 用户处理预警时 THEN Financial_Sentiment_System SHALL 更新预警状态并记录处理人和时间
4. WHEN 预警级别为高时 THEN Financial_Sentiment_System SHALL 使用醒目的红色标识显示

### Requirement 7: 系统API接口

**User Story:** As a 开发者, I want 标准化的RESTful API接口, so that 我可以集成系统功能到其他应用。

#### Acceptance Criteria

1. WHEN 调用健康检查API时 THEN Financial_Sentiment_System SHALL 返回系统状态和版本信息
2. WHEN 调用舆情分析API时 THEN Financial_Sentiment_System SHALL 返回文本的情感分析结果
3. WHEN 调用风险计算API时 THEN Financial_Sentiment_System SHALL 返回指定股票的风险指标
4. WHEN 调用数据查询API时 THEN Financial_Sentiment_System SHALL 返回符合条件的数据列表
5. IF API请求参数无效 THEN Financial_Sentiment_System SHALL 返回400状态码和错误描述

### Requirement 8: 数据序列化与存储

**User Story:** As a 系统管理员, I want 数据能够正确序列化存储和读取, so that 数据不会丢失或损坏。

#### Acceptance Criteria

1. WHEN 存储舆情数据到JSON文件时 THEN Financial_Sentiment_System SHALL 正确序列化所有字段
2. WHEN 从JSON文件读取数据时 THEN Financial_Sentiment_System SHALL 正确反序列化为原始数据结构
3. WHEN 存储数据到数据库时 THEN Financial_Sentiment_System SHALL 使用事务确保数据一致性
4. WHEN 数据格式转换时 THEN Financial_Sentiment_System SHALL 保持数据精度和完整性
