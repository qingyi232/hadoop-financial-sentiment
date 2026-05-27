#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
import sqlite3
from datetime import datetime
from collections import defaultdict

def check_data_coordination():
    print("=" * 80)
    print("金融市场舆情与投资风险分析系统 - 数据协调性检查报告")
    print("=" * 80)
    print(f"检查时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    data_dir = 'data'
    
    # 1. 检查各模块数据量
    print("1. 数据量统计")
    print("-" * 80)
    
    data_counts = {}
    
    # 社交媒体数据
    social_media_dir = os.path.join(data_dir, 'social_media')
    if os.path.exists(social_media_dir):
        social_files = [f for f in os.listdir(social_media_dir) if f.endswith('.json')]
        data_counts['social_media'] = len(social_files)
        print(f"社交媒体数据文件: {len(social_files)}")
        
        # 统计实际数据条数
        total_social = 0
        for filename in social_files[:10]:
            filepath = os.path.join(social_media_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    total_social += len(data)
                else:
                    total_social += 1
        print(f"  示例统计(前10个文件): {total_social} 条数据")
    
    # 新闻数据
    news_dir = os.path.join(data_dir, 'news')
    if os.path.exists(news_dir):
        news_files = [f for f in os.listdir(news_dir) if f.endswith('.json')]
        data_counts['news'] = len(news_files)
        print(f"新闻数据文件: {len(news_files)}")
        
        # 统计实际数据条数
        total_news = 0
        for filename in news_files[:10]:
            filepath = os.path.join(news_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    total_news += len(data)
                else:
                    total_news += 1
        print(f"  示例统计(前10个文件): {total_news} 条数据")
    
    # 市场数据
    market_dir = os.path.join(data_dir, 'market')
    if os.path.exists(market_dir):
        market_files = [f for f in os.listdir(market_dir) if f.endswith('.json')]
        data_counts['market'] = len(market_files)
        print(f"市场数据文件: {len(market_files)}")
        
        # 统计股票代码
        stock_codes = set()
        for filename in market_files[:100]:
            filepath = os.path.join(market_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                stock_code = data.get('stock_code', '')
                if stock_code:
                    stock_codes.add(stock_code)
        print(f"  涉及股票数量: {len(stock_codes)}")
        print(f"  股票代码: {', '.join(sorted(stock_codes)[:10])}...")
    
    # 情感分析数据
    sentiment_dir = os.path.join(data_dir, 'sentiment_analysis')
    if os.path.exists(sentiment_dir):
        sentiment_files = [f for f in os.listdir(sentiment_dir) if f.endswith('.json')]
        data_counts['sentiment_analysis'] = len(sentiment_files)
        print(f"情感分析文件: {len(sentiment_files)}")
        
        # 统计情感分布
        sentiment_stats = defaultdict(int)
        for filename in sentiment_files[:10]:
            filepath = os.path.join(sentiment_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                results = json.load(f)
                if isinstance(results, list):
                    for result in results:
                        sentiment = result.get('sentiment', 'neutral')
                        sentiment_stats[sentiment] += 1
        print(f"  情感分布(示例):")
        for sentiment, count in sentiment_stats.items():
            print(f"    {sentiment}: {count}")
    
    # 风险报告
    reports_dir = os.path.join(data_dir, 'reports')
    if os.path.exists(reports_dir):
        risk_files = [f for f in os.listdir(reports_dir) if f.startswith('risk_report_') and f.endswith('.json')]
        sentiment_files = [f for f in os.listdir(reports_dir) if f.startswith('sentiment_report_') and f.endswith('.json')]
        data_counts['risk_reports'] = len(risk_files)
        data_counts['sentiment_reports'] = len(sentiment_files)
        print(f"风险报告文件: {len(risk_files)}")
        print(f"舆情报告文件: {len(sentiment_files)}")
    
    # 预警数据
    alerts_dir = os.path.join(data_dir, 'alerts')
    if os.path.exists(alerts_dir):
        alert_files = [f for f in os.listdir(alerts_dir) if f.endswith('.json')]
        data_counts['alerts'] = len(alert_files)
        print(f"预警文件: {len(alert_files)}")
    
    print()
    
    # 2. 检查数据仓库
    print("2. 数据仓库检查")
    print("-" * 80)
    
    warehouse_dir = os.path.join(data_dir, 'warehouse')
    if os.path.exists(warehouse_dir):
        db_path = os.path.join(warehouse_dir, 'financial_sentiment.db')
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # 检查表是否存在
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            print(f"数据表数量: {len(tables)}")
            
            for table in tables:
                table_name = table[0]
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"  {table_name}: {count} 条记录")
            
            conn.close()
        else:
            print("数据仓库数据库文件不存在")
    else:
        print("数据仓库目录不存在")
    
    print()
    
    # 3. 检查数据流程完整性
    print("3. 数据流程完整性检查")
    print("-" * 80)
    
    data_flow_status = []
    
    # 检查数据采集
    if data_counts.get('social_media', 0) > 0 and data_counts.get('news', 0) > 0 and data_counts.get('market', 0) > 0:
        data_flow_status.append(("数据采集模块", "✓ 正常", "社交媒体、新闻、市场数据已采集"))
    else:
        data_flow_status.append(("数据采集模块", "✗ 异常", "部分数据缺失"))
    
    # 检查情感分析
    if data_counts.get('sentiment_analysis', 0) > 0:
        data_flow_status.append(("情感分析模块", "✓ 正常", f"已生成 {data_counts['sentiment_analysis']} 个分析文件"))
    else:
        data_flow_status.append(("情感分析模块", "✗ 异常", "情感分析结果缺失"))
    
    # 检查风险计算
    if data_counts.get('risk_reports', 0) > 0:
        data_flow_status.append(("风险计算模块", "✓ 正常", f"已生成 {data_counts['risk_reports']} 个风险报告"))
    else:
        data_flow_status.append(("风险计算模块", "✗ 异常", "风险报告缺失"))
    
    # 检查舆情报告
    if data_counts.get('sentiment_reports', 0) > 0:
        data_flow_status.append(("舆情报告模块", "✓ 正常", f"已生成 {data_counts['sentiment_reports']} 个舆情报告"))
    else:
        data_flow_status.append(("舆情报告模块", "✗ 异常", "舆情报告缺失"))
    
    # 检查预警生成
    if data_counts.get('alerts', 0) > 0:
        data_flow_status.append(("预警生成模块", "✓ 正常", f"已生成 {data_counts['alerts']} 个预警文件"))
    else:
        data_flow_status.append(("预警生成模块", "✗ 异常", "预警文件缺失"))
    
    for module, status, detail in data_flow_status:
        print(f"{module}: {status}")
        print(f"  {detail}")
    
    print()
    
    # 4. 检查数据协调性
    print("4. 数据协调性检查")
    print("-" * 80)
    
    coordination_score = 0
    max_score = 5
    
    # 检查数据采集到情感分析的协调性
    if data_counts.get('social_media', 0) > 0 and data_counts.get('sentiment_analysis', 0) > 0:
        print("✓ 数据采集 → 情感分析: 协调")
        coordination_score += 1
    else:
        print("✗ 数据采集 → 情感分析: 不协调")
    
    # 检查情感分析到舆情报告的协调性
    if data_counts.get('sentiment_analysis', 0) > 0 and data_counts.get('sentiment_reports', 0) > 0:
        print("✓ 情感分析 → 舆情报告: 协调")
        coordination_score += 1
    else:
        print("✗ 情感分析 → 舆情报告: 不协调")
    
    # 检查市场数据到风险计算的协调性
    if data_counts.get('market', 0) > 0 and data_counts.get('risk_reports', 0) > 0:
        print("✓ 市场数据 → 风险计算: 协调")
        coordination_score += 1
    else:
        print("✗ 市场数据 → 风险计算: 不协调")
    
    # 检查风险计算到预警生成的协调性
    if data_counts.get('risk_reports', 0) > 0 and data_counts.get('alerts', 0) > 0:
        print("✓ 风险计算 → 预警生成: 协调")
        coordination_score += 1
    else:
        print("✗ 风险计算 → 预警生成: 不协调")
    
    # 检查数据仓库的协调性
    if os.path.exists(os.path.join(warehouse_dir, 'financial_sentiment.db')):
        print("✓ 数据仓库: 正常")
        coordination_score += 1
    else:
        print("✗ 数据仓库: 异常")
    
    coordination_percentage = (coordination_score / max_score) * 100
    print()
    print(f"数据协调性评分: {coordination_score}/{max_score} ({coordination_percentage:.1f}%)")
    
    print()
    
    # 5. 总结
    print("5. 总结")
    print("-" * 80)
    
    total_data_files = sum(data_counts.values())
    print(f"总数据文件数: {total_data_files}")
    print(f"数据协调性: {coordination_percentage:.1f}%")
    
    if coordination_percentage >= 80:
        print("系统状态: 优秀 - 各模块数据协调流畅")
    elif coordination_percentage >= 60:
        print("系统状态: 良好 - 大部分模块数据协调")
    else:
        print("系统状态: 需要改进 - 部分模块数据不协调")
    
    print()
    print("=" * 80)
    print("检查完成")
    print("=" * 80)

if __name__ == '__main__':
    check_data_coordination()