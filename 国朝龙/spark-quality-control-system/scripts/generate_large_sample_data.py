#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import json
import random
from datetime import datetime, timedelta

def generate_large_sample_data():
    print("生成大量示例数据...")
    
    data_dir = 'data'
    os.makedirs(data_dir, exist_ok=True)
    
    social_media_dir = os.path.join(data_dir, 'social_media')
    news_dir = os.path.join(data_dir, 'news')
    market_dir = os.path.join(data_dir, 'market')
    
    os.makedirs(social_media_dir, exist_ok=True)
    os.makedirs(news_dir, exist_ok=True)
    os.makedirs(market_dir, exist_ok=True)
    
    # 生成社交媒体数据（100条）
    print("生成社交媒体数据...")
    platforms = ['weibo', 'wechat', 'douyin', 'zhihu', 'tieba']
    keywords = ['股票', '基金', '投资', '金融', '市场', 'A股', '港股', '美股', '区块链', '数字货币']
    positive_words = ['上涨', '增长', '利好', '突破', '创新高', '强势', '看好', '推荐', '买入', '增持', '优秀', '强劲', '繁荣', '牛市', '盈利', '收益']
    negative_words = ['下跌', '暴跌', '利空', '跌破', '创新低', '弱势', '看空', '不推荐', '卖出', '减持', '糟糕', '疲软', '萧条', '熊市', '亏损', '损失']
    
    for i in range(100):
        sentiment_type = random.choice(['positive', 'negative', 'neutral'])
        if sentiment_type == 'positive':
            word = random.choice(positive_words)
            sentiment_score = random.uniform(0.6, 0.95)
        elif sentiment_type == 'negative':
            word = random.choice(negative_words)
            sentiment_score = random.uniform(0.05, 0.4)
        else:
            word = '市场'
            sentiment_score = random.uniform(0.4, 0.6)
        
        social_data = {
            'id': f'social_{i}',
            'source': 'social_media',
            'platform': random.choice(platforms),
            'content': f'关于{random.choice(keywords)}的讨论内容示例 {i}，市场{word}，前景{random.choice(["乐观", "悲观", "稳定"])}',
            'user_id': f'user_{random.randint(1, 10000)}',
            'timestamp': (datetime.now() - timedelta(hours=random.randint(0, 168))).isoformat(),
            'likes': random.randint(10, 5000),
            'comments': random.randint(5, 2000),
            'shares': random.randint(2, 1000)
        }
        
        filename = os.path.join(social_media_dir, f'social_{i}.json')
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(social_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 社交媒体数据生成完成：100条")
    
    # 生成新闻数据（50条）
    print("生成新闻数据...")
    news_sources = ['财经新闻', '证券时报', '上海证券报', '中国证券报', '第一财经', '21世纪经济报道', '财新网', '界面新闻', '澎湃新闻', '华尔街见闻']
    news_categories = ['市场动态', '政策解读', '公司新闻', '行业分析', '国际财经', '宏观经济', '投资策略', '风险提示']
    
    for i in range(50):
        sentiment_type = random.choice(['positive', 'negative', 'neutral'])
        if sentiment_type == 'positive':
            category = '利好消息'
            sentiment_score = random.uniform(0.6, 0.95)
        elif sentiment_type == 'negative':
            category = '利空消息'
            sentiment_score = random.uniform(0.05, 0.4)
        else:
            category = '中性消息'
            sentiment_score = random.uniform(0.4, 0.6)
        
        news_data = {
            'id': f'news_{i}',
            'source': 'news',
            'platform': random.choice(news_sources),
            'title': f'{random.choice(news_sources)}{category}示例 {i}：{random.choice(keywords)}市场{random.choice(["上涨", "下跌", "震荡"])}',
            'content': f'{random.choice(news_sources)}{category}内容示例，包含金融市场相关信息 {i}，{random.choice(["市场表现良好", "市场波动较大", "市场趋于稳定"])}',
            'author': f'author_{random.randint(1, 100)}',
            'timestamp': (datetime.now() - timedelta(hours=random.randint(0, 720))).isoformat(),
            'url': f'https://example.com/news/{i}'
        }
        
        filename = os.path.join(news_dir, f'news_{i}.json')
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 新闻数据生成完成：50条")
    
    # 生成市场数据（30天历史数据，每天5只股票）
    print("生成市场数据...")
    stocks = [
        {'code': '000001', 'name': '平安银行'},
        {'code': '000002', 'name': '万科A'},
        {'code': '600000', 'name': '浦发银行'},
        {'code': '600036', 'name': '招商银行'},
        {'code': '601398', 'name': '工商银行'},
        {'code': '000858', 'name': '五粮液'},
        {'code': '600519', 'name': '贵州茅台'},
        {'code': '000725', 'name': '京东方A'},
        {'code': '600276', 'name': '恒瑞医药'}
    ]
    
    base_price = 10.0
    for day in range(30):
        for stock_idx, stock in enumerate(stocks):
            price_change = random.uniform(-0.5, 0.5)
            price = base_price + price_change + day * 0.02
            
            market_data = {
                'id': f'market_{day}_{stock_idx}',
                'source': 'market',
                'stock_code': stock['code'],
                'stock_name': stock['name'],
                'price': round(price, 2),
                'change': round(price_change, 2),
                'change_percent': round(price_change / price * 100, 2),
                'volume': random.randint(100000, 10000000),
                'timestamp': (datetime.now() - timedelta(days=30-day, hours=random.randint(9, 15))).isoformat()
            }
            
            filename = os.path.join(market_dir, f'market_{day}_{stock_idx}.json')
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(market_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 市场数据生成完成：{30 * len(stocks)}条")
    
    print("\n✓ 大量示例数据生成完成")
    print(f"  - 社交媒体数据：100条")
    print(f"  - 新闻数据：50条")
    print(f"  - 市场数据：{30 * len(stocks)}条")
    print(f"  - 总计：{100 + 50 + 30 * len(stocks)}条")

if __name__ == "__main__":
    generate_large_sample_data()
