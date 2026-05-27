#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
from datetime import datetime

def check_data_completeness():
    print("检查数据完整性...")
    
    data_dir = 'data'
    
    # 检查社交媒体数据
    social_media_dir = os.path.join(data_dir, 'social_media')
    if os.path.exists(social_media_dir):
        social_files = [f for f in os.listdir(social_media_dir) if f.endswith('.json')]
        print(f"\n✓ 社交媒体数据文件：{len(social_files)}个")
        
        if len(social_files) >= 100:
            print("  ✓ 数据量充足（>= 100条）")
        else:
            print(f"  ⚠ 数据量不足（{len(social_files)}条）")
            
        # 检查数据质量
        sample_file = os.path.join(social_media_dir, social_files[0])
        with open(sample_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        required_fields = ['id', 'source', 'platform', 'content', 'user_id', 'timestamp', 'likes', 'comments', 'shares']
        missing_fields = [field for field in required_fields if field not in data]
        
        if not missing_fields:
            print("  ✓ 数据字段完整")
        else:
            print(f"  ✗ 缺少字段：{', '.join(missing_fields)}")
            
        # 检查情感分布
        sentiment_count = {'positive': 0, 'negative': 0, 'neutral': 0}
        
        for filename in social_files[:20]:
            filepath = os.path.join(social_media_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                content = data.get('content', '')
                
            positive_words = ['上涨', '增长', '利好', '突破', '创新高', '强势', '看好', '推荐']
            negative_words = ['下跌', '暴跌', '利空', '跌破', '创新低', '弱势', '看空', '不推荐']
            
            for word in positive_words:
                if word in content:
                    sentiment_count['positive'] += 1
                    break
            for word in negative_words:
                if word in content:
                    sentiment_count['negative'] += 1
                    break
                    
        total = sum(sentiment_count.values())
        if total > 0:
            print(f"  ✓ 情感分布：正面{sentiment_count['positive']}, 负面{sentiment_count['negative']}, 中性{total - sentiment_count['positive'] - sentiment_count['negative']}")
    else:
        print("\n✗ 社交媒体数据目录不存在")
    
    # 检查新闻数据
    news_dir = os.path.join(data_dir, 'news')
    if os.path.exists(news_dir):
        news_files = [f for f in os.listdir(news_dir) if f.endswith('.json')]
        print(f"\n✓ 新闻数据文件：{len(news_files)}个")
        
        if len(news_files) >= 50:
            print("  ✓ 数据量充足（>= 50条）")
        else:
            print(f"  ⚠ 数据量不足（{len(news_files)}条）")
            
        # 检查数据质量
        sample_file = os.path.join(news_dir, news_files[0])
        with open(sample_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        required_fields = ['id', 'source', 'platform', 'title', 'content', 'author', 'timestamp', 'url']
        missing_fields = [field for field in required_fields if field not in data]
        
        if not missing_fields:
            print("  ✓ 数据字段完整")
        else:
            print(f"  ✗ 缺少字段：{', '.join(missing_fields)}")
    else:
        print("\n✗ 新闻数据目录不存在")
    
    # 检查市场数据
    market_dir = os.path.join(data_dir, 'market')
    if os.path.exists(market_dir):
        market_files = [f for f in os.listdir(market_dir) if f.endswith('.json')]
        print(f"\n✓ 市场数据文件：{len(market_files)}个")
        
        if len(market_files) >= 270:
            print("  ✓ 数据量充足（>= 270条）")
        else:
            print(f"  ⚠ 数据量不足（{len(market_files)}条）")
            
        # 检查数据质量
        sample_file = os.path.join(market_dir, market_files[0])
        with open(sample_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        required_fields = ['id', 'source', 'stock_code', 'stock_name', 'price', 'change', 'change_percent', 'volume', 'timestamp']
        missing_fields = [field for field in required_fields if field not in data]
        
        if not missing_fields:
            print("  ✓ 数据字段完整")
        else:
            print(f"  ✗ 缺少字段：{', '.join(missing_fields)}")
            
        # 检查股票覆盖
        stock_codes = set()
        for filename in market_files[:100]:
            filepath = os.path.join(market_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                stock_code = data.get('stock_code', '')
                if stock_code:
                    stock_codes.add(stock_code)
                    
        print(f"  ✓ 股票覆盖：{len(stock_codes)}只")
    else:
        print("\n✗ 市场数据目录不存在")
    
    # 检查分析结果
    sentiment_analysis_dir = os.path.join(data_dir, 'sentiment_analysis')
    if os.path.exists(sentiment_analysis_dir):
        sentiment_files = [f for f in os.listdir(sentiment_analysis_dir) if f.endswith('.json')]
        print(f"\n✓ 情感分析结果文件：{len(sentiment_files)}个")
        
        if len(sentiment_files) > 0:
            print("  ✓ 情感分析结果已生成")
    else:
        print("\n✗ 情感分析结果目录不存在")
    
    # 检查报告
    reports_dir = os.path.join(data_dir, 'reports')
    if os.path.exists(reports_dir):
        report_files = [f for f in os.listdir(reports_dir) if f.endswith('.json')]
        print(f"\n✓ 分析报告文件：{len(report_files)}个")
        
        sentiment_reports = [f for f in report_files if 'sentiment' in f]
        risk_reports = [f for f in report_files if 'risk' in f]
        
        print(f"  ✓ 舆情报告：{len(sentiment_reports)}个")
        print(f"  ✓ 风险报告：{len(risk_reports)}个")
    else:
        print("\n✗ 分析报告目录不存在")
    
    # 检查数据仓库
    warehouse_dir = os.path.join(data_dir, 'warehouse')
    if os.path.exists(warehouse_dir):
        db_files = [f for f in os.listdir(warehouse_dir) if f.endswith('.db')]
        print(f"\n✓ 数据仓库文件：{len(db_files)}个")
        
        if len(db_files) > 0:
            print("  ✓ 数据仓库已初始化")
    else:
        print("\n✗ 数据仓库目录不存在")
    
    # 总结
    print("\n" + "="*50)
    print("数据完整性检查总结")
    print("="*50)
    
    total_data_files = 0
    if os.path.exists(social_media_dir):
        total_data_files += len([f for f in os.listdir(social_media_dir) if f.endswith('.json')])
    if os.path.exists(news_dir):
        total_data_files += len([f for f in os.listdir(news_dir) if f.endswith('.json')])
    if os.path.exists(market_dir):
        total_data_files += len([f for f in os.listdir(market_dir) if f.endswith('.json')])
    
    print(f"总数据文件数：{total_data_files}")
    print(f"目标数据量：420条")
    
    if total_data_files >= 420:
        print("✓ 数据完整性：良好")
    else:
        print(f"⚠ 数据完整性：一般（{total_data_files}/420）")

if __name__ == "__main__":
    check_data_completeness()
