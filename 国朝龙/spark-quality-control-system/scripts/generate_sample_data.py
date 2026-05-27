#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import json
import pymysql
from datetime import datetime, timedelta
import random

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config.config_manager import ConfigManager

def generate_sample_data(use_mysql=False):
    print("生成示例数据...")
    
    # 获取当前日期
    current_date = datetime.now().strftime('%Y-%m-%d')
    current_datetime = datetime.now()
    
    data_dir = os.path.join(BASE_DIR, 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    social_media_dir = os.path.join(data_dir, 'social_media')
    news_dir = os.path.join(data_dir, 'news')
    market_dir = os.path.join(data_dir, 'market')
    
    os.makedirs(social_media_dir, exist_ok=True)
    os.makedirs(news_dir, exist_ok=True)
    os.makedirs(market_dir, exist_ok=True)
    
    # 生成社交媒体数据
    social_media_data = []
    for i in range(20):
        social_data = {
            'id': f'social_{i}',
            'source': 'social_media',
            'platform': 'weibo',
            'content': f'关于{random.choice(["平安银行", "万科A", "招商银行", "贵州茅台", "中国平安"])}{random.choice(["股票表现良好", "股价上涨", "业绩超预期", "市场关注度高", "投资价值凸显"])} {i}',
            'user_id': f'user_{i}',
            'timestamp': current_datetime.isoformat(),
            'likes': 100 + i * 10,
            'comments': 50 + i * 5,
            'shares': 20 + i * 2
        }
        
        filename = os.path.join(social_media_dir, f'social_{i}.json')
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(social_data, f, ensure_ascii=False, indent=2)
        social_media_data.append(social_data)
            
    # 生成新闻数据
    news_data = []
    for i in range(10):
        news_data_item = {
            'id': f'news_{i}',
            'source': 'news',
            'platform': '财经新闻',
            'title': f'{random.choice(["金融市场", "股票行情", "行业分析", "宏观经济", "政策解读"])}{random.choice(["最新动态", "深度分析", "专家观点", "市场展望", "投资建议"])}{i}',
            'content': f'财经新闻内容示例，包含{random.choice(["金融市场", "股票市场", "债券市场", "基金市场", "期货市场"])}{random.choice(["表现良好", "波动加剧", "走势分析", "投资机会", "风险提示"])}{i}',
            'author': f'author_{i}',
            'timestamp': current_datetime.isoformat(),
            'url': f'https://example.com/news/{i}'
        }
        
        filename = os.path.join(news_dir, f'news_{i}.json')
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(news_data_item, f, ensure_ascii=False, indent=2)
        news_data.append(news_data_item)
            
    # 生成市场数据
    market_data = []
    stocks = [
        {'code': '000001', 'name': '平安银行'},
        {'code': '000002', 'name': '万科A'},
        {'code': '600000', 'name': '浦发银行'},
        {'code': '600036', 'name': '招商银行'},
        {'code': '601398', 'name': '工商银行'},
        {'code': '600519', 'name': '贵州茅台'},
        {'code': '000858', 'name': '五粮液'},
        {'code': '002594', 'name': '比亚迪'},
        {'code': '300750', 'name': '宁德时代'},
        {'code': '601318', 'name': '中国平安'}
    ]
    
    for i, stock in enumerate(stocks):
        market_data_item = {
            'id': f'market_{i}',
            'source': 'market',
            'stock_code': stock['code'],
            'stock_name': stock['name'],
            'price': round(random.uniform(5, 200), 2),
            'change': round(random.uniform(-5, 5), 2),
            'change_percent': round(random.uniform(-3, 3), 2),
            'volume': random.randint(1000000, 10000000),
            'timestamp': current_datetime.isoformat()
        }
        
        filename = os.path.join(market_dir, f'market_{stock["code"]}.json')
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(market_data_item, f, ensure_ascii=False, indent=2)
        market_data.append(market_data_item)
    
    # 生成情感数据
    sentiment_data = []
    sentiment_labels = ['positive', 'negative', 'neutral']
    for i in range(100):  # 生成100条情感数据
        # 随机选择1-3只股票
        selected_stocks = random.sample(stocks, random.randint(1, 3))
        stock_codes = [stock['code'] for stock in selected_stocks]
        
        sentiment_data_item = {
            'content': f'关于{"、".join([stock["name"] for stock in selected_stocks])}{random.choice(["股票表现良好", "股价上涨", "业绩超预期", "市场关注度高", "投资价值凸显", "面临挑战", "股价下跌", "业绩不佳", "市场谨慎", "存在风险"])}{i}',
            'source': random.choice(['social_media', 'news']),
            'sentiment_label': random.choice(sentiment_labels),
            'sentiment_score': round(random.uniform(-1.0, 1.0), 2),
            'publish_time': current_datetime.isoformat(),
            'stock_codes': stock_codes,
            'keywords': random.sample(['金融', '股票', '市场', '投资', '风险', '机会', '业绩', '政策'], 3),
            'likes': random.randint(0, 1000),
            'comments': random.randint(0, 500),
            'shares': random.randint(0, 200)
        }
        sentiment_data.append(sentiment_data_item)
    
    # 生成风险指标数据
    risk_indicators_data = []
    risk_levels = ['low', 'medium', 'high']
    for stock in stocks:
        risk_data_item = {
            'stock_code': stock['code'],
            'date': current_date,
            'market_risk_score': round(random.uniform(0, 100), 2),
            'sentiment_risk_score': round(random.uniform(0, 100), 2),
            'comprehensive_risk_score': round(random.uniform(0, 100), 2),
            'risk_level': random.choice(risk_levels),
            'volatility': round(random.uniform(0.5, 5.0), 2),
            'max_drawdown': round(random.uniform(0, 20), 2),
            'beta': round(random.uniform(0.5, 1.5), 2),
            'var': round(random.uniform(0, 10), 2)
        }
        risk_indicators_data.append(risk_data_item)
    
    # 生成热点事件数据
    hot_events_data = []
    event_types = ['政策发布', '公司公告', '行业动态', '宏观经济', '突发事件']
    for i in range(15):
        # 随机选择2-5只受影响股票
        affected_stocks = random.sample(stocks, random.randint(2, 5))
        affected_stock_codes = [stock['code'] for stock in affected_stocks]
        
        event_data_item = {
            'event_title': f'{random.choice(event_types)}{random.choice(["影响市场走势", "引发投资者关注", "对行业产生重大影响", "改变投资逻辑", "带来新机遇"])}{i}',
            'keywords': random.sample(['金融', '股票', '市场', '投资', '风险', '机会', '政策', '经济', '行业', '公司'], 5),
            'start_time': current_datetime.isoformat(),
            'end_time': (current_datetime + timedelta(hours=random.randint(1, 24))).isoformat(),
            'affected_stocks': affected_stock_codes,
            'impact_scope': random.choice(['全国', '行业', '区域', '个股']),
            'heat_score': round(random.uniform(50, 100), 2),
            'event_type': random.choice(event_types),
            'description': f'详细描述{random.choice(event_types)}{i}的具体内容和影响...'
        }
        hot_events_data.append(event_data_item)
    
    # 生成预警记录数据
    alert_records_data = []
    alert_types = ['风险预警', '机会提示', '异常波动', '重大事件']
    alert_levels = ['low', 'medium', 'high']
    for i in range(20):
        alert_data_item = {
            'alert_type': random.choice(alert_types),
            'alert_level': random.choice(alert_levels),
            'stock_code': random.choice(stocks)['code'],
            'trigger_condition': f'{random.choice(["股价波动", "成交量异常", "舆情突变", "风险指标超标"])}{random.choice(["超过阈值", "达到警戒值", "出现异常变化", "突破关键点位"])}.',
            'trigger_value': round(random.uniform(0, 100), 2),
            'threshold_value': round(random.uniform(0, 100), 2),
            'message': f'关于{random.choice(["平安银行", "万科A", "招商银行", "贵州茅台", "中国平安"])}{random.choice(["股票表现良好", "股价上涨", "业绩超预期", "市场关注度高", "投资价值凸显", "面临挑战", "股价下跌", "业绩不佳", "市场谨慎", "存在风险"])}{i}，触发{random.choice(alert_levels)}级预警。',
            'status': 'pending'
        }
        alert_records_data.append(alert_data_item)
    
    print("✓ 示例数据生成完成")
    
    # 存储数据到SQLite数据库（系统默认使用的数据库）
    print("将数据存储到SQLite数据库...")
    try:
        # 获取SQLite数据库路径
        sqlite_db_path = os.path.join(BASE_DIR, 'data', 'warehouse', 'financial_sentiment.db')
        os.makedirs(os.path.dirname(sqlite_db_path), exist_ok=True)
        
        # 连接SQLite数据库
        import sqlite3
        conn = sqlite3.connect(sqlite_db_path)
        cursor = conn.cursor()
        
        # 创建必要的表结构
        tables = [
            '''CREATE TABLE IF NOT EXISTS stock_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code VARCHAR(20) UNIQUE NOT NULL,
                stock_name VARCHAR(100) NOT NULL,
                sector VARCHAR(50) NOT NULL,
                market_cap REAL,
                listing_date VARCHAR(10),
                status VARCHAR(20) DEFAULT 'active',
                created_at VARCHAR(30),
                updated_at VARCHAR(30)
            )''',
            '''CREATE TABLE IF NOT EXISTS stock_daily (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code VARCHAR(20) NOT NULL,
                trade_date VARCHAR(10) NOT NULL,
                open_price REAL NOT NULL,
                close_price REAL NOT NULL,
                high_price REAL NOT NULL,
                low_price REAL NOT NULL,
                volume BIGINT NOT NULL,
                turnover REAL,
                change_percent REAL,
                created_at VARCHAR(30),
                UNIQUE(stock_code, trade_date)
            )''',
            '''CREATE TABLE IF NOT EXISTS sentiment_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                source VARCHAR(50) NOT NULL,
                sentiment_score REAL NOT NULL,
                sentiment_label VARCHAR(20) NOT NULL,
                publish_time VARCHAR(30) NOT NULL,
                stock_codes TEXT,
                keywords TEXT,
                likes INT DEFAULT 0,
                comments INT DEFAULT 0,
                shares INT DEFAULT 0,
                created_at VARCHAR(30)
            )''',
            '''CREATE TABLE IF NOT EXISTS risk_indicators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code VARCHAR(20) NOT NULL,
                date VARCHAR(10) NOT NULL,
                market_risk_score REAL NOT NULL,
                sentiment_risk_score REAL NOT NULL,
                comprehensive_risk_score REAL NOT NULL,
                risk_level VARCHAR(20) NOT NULL,
                volatility REAL,
                max_drawdown REAL,
                beta REAL,
                var REAL,
                created_at VARCHAR(30),
                UNIQUE(stock_code, date)
            )''',
            '''CREATE TABLE IF NOT EXISTS alert_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type VARCHAR(50) NOT NULL,
                alert_level VARCHAR(20) NOT NULL,
                stock_code VARCHAR(20),
                trigger_condition TEXT NOT NULL,
                trigger_value REAL,
                threshold_value REAL,
                message TEXT,
                status VARCHAR(20) DEFAULT 'pending',
                created_at VARCHAR(30),
                resolved_at VARCHAR(30),
                resolved_by VARCHAR(100)
            )''',
            '''CREATE TABLE IF NOT EXISTS hot_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_title VARCHAR(255) NOT NULL,
                keywords TEXT NOT NULL,
                start_time VARCHAR(30) NOT NULL,
                end_time VARCHAR(30),
                affected_stocks TEXT,
                impact_scope VARCHAR(50),
                heat_score REAL NOT NULL,
                event_type VARCHAR(50),
                description TEXT,
                created_at VARCHAR(30)
            )''',
            '''CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(255) NOT NULL,
                report_type VARCHAR(50) NOT NULL,
                report_date VARCHAR(10) NOT NULL,
                content TEXT NOT NULL,
                generated_at VARCHAR(30) NOT NULL,
                template VARCHAR(100) NOT NULL,
                status VARCHAR(20) DEFAULT 'generated',
                created_at VARCHAR(30)
            )'''
        ]
        
        for table_sql in tables:
            cursor.execute(table_sql)
        conn.commit()
        print("✓ SQLite表结构创建完成")
        
        # 插入股票信息
        for stock in stocks:
            cursor.execute('''
                INSERT OR REPLACE INTO stock_info 
                (stock_code, stock_name, sector, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (stock['code'], stock['name'], '金融', datetime.now().isoformat(), datetime.now().isoformat()))
        
        # 插入情感数据
        for data in sentiment_data:
            cursor.execute('''
                INSERT INTO sentiment_data 
                (content, source, sentiment_score, sentiment_label, publish_time, 
                 stock_codes, keywords, likes, comments, shares, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (data['content'], data['source'], data['sentiment_score'], data['sentiment_label'], 
                  data['publish_time'], json.dumps(data['stock_codes']), 
                  json.dumps(data['keywords']), data['likes'], data['comments'], data['shares'], 
                  datetime.now().isoformat()))
        
        # 插入风险指标数据
        for data in risk_indicators_data:
            cursor.execute('''
                INSERT OR REPLACE INTO risk_indicators 
                (stock_code, date, market_risk_score, sentiment_risk_score, comprehensive_risk_score,
                 risk_level, volatility, max_drawdown, beta, var, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (data['stock_code'], data['date'], data['market_risk_score'], data['sentiment_risk_score'], 
                  data['comprehensive_risk_score'], data['risk_level'], data['volatility'], 
                  data['max_drawdown'], data['beta'], data['var'], datetime.now().isoformat()))
        
        # 插入热点事件数据
        for data in hot_events_data:
            cursor.execute('''
                INSERT INTO hot_events (event_title, keywords, start_time, end_time, affected_stocks, impact_scope,
                                     heat_score, event_type, description, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (data['event_title'], json.dumps(data['keywords']), 
                  data['start_time'], data['end_time'], 
                  json.dumps(data['affected_stocks']), data['impact_scope'], 
                  data['heat_score'], data['event_type'], data['description'], 
                  datetime.now().isoformat()))
        
        # 插入预警记录数据
        for data in alert_records_data:
            cursor.execute('''
                INSERT INTO alert_records (alert_type, alert_level, stock_code, trigger_condition, trigger_value,
                                        threshold_value, message, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (data['alert_type'], data['alert_level'], data['stock_code'], data['trigger_condition'], 
                  data['trigger_value'], data['threshold_value'], data['message'], data['status'], 
                  datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        print("✓ 数据成功存储到SQLite数据库")
    except Exception as e:
        print(f"存储数据到SQLite失败: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # 如果需要存储到MySQL
    if use_mysql:
        print("将数据存储到MySQL...")
        try:
            config_manager = ConfigManager()
            mysql_config = config_manager.get('mysql')
            
            # 连接MySQL
            conn = pymysql.connect(
                host=mysql_config['host'],
                port=mysql_config['port'],
                user=mysql_config['user'],
                password=mysql_config['password'],
                charset=mysql_config['charset']
            )
            cursor = conn.cursor()
            
            # 创建数据库
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {mysql_config['database']} CHARACTER SET {mysql_config['charset']}")
            cursor.execute(f"USE {mysql_config['database']}")
            
            # 创建社交媒体表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS social_media (
                id VARCHAR(50) PRIMARY KEY,
                source VARCHAR(50),
                platform VARCHAR(50),
                content TEXT,
                user_id VARCHAR(50),
                timestamp DATETIME,
                likes INT,
                comments INT,
                shares INT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # 创建新闻表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS news (
                id VARCHAR(50) PRIMARY KEY,
                source VARCHAR(50),
                platform VARCHAR(50),
                title VARCHAR(255),
                content TEXT,
                author VARCHAR(100),
                timestamp DATETIME,
                url VARCHAR(255)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # 创建市场数据表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS market_data (
                id VARCHAR(50) PRIMARY KEY,
                source VARCHAR(50),
                stock_code VARCHAR(20),
                stock_name VARCHAR(100),
                price DECIMAL(10,2),
                price_change DECIMAL(10,2),
                change_percent DECIMAL(5,2),
                volume BIGINT,
                timestamp DATETIME
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # 创建情感数据表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS sentiment_data (
                id INT AUTO_INCREMENT PRIMARY KEY,
                content TEXT NOT NULL,
                source VARCHAR(50) NOT NULL,
                sentiment_score DECIMAL(4,2) NOT NULL,
                sentiment_label VARCHAR(20) NOT NULL,
                publish_time DATETIME NOT NULL,
                stock_codes TEXT,
                keywords TEXT,
                likes INT DEFAULT 0,
                comments INT DEFAULT 0,
                shares INT DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # 创建风险指标表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS risk_indicators (
                id INT AUTO_INCREMENT PRIMARY KEY,
                stock_code VARCHAR(20) NOT NULL,
                date VARCHAR(10) NOT NULL,
                market_risk_score DECIMAL(5,2) NOT NULL,
                sentiment_risk_score DECIMAL(5,2) NOT NULL,
                comprehensive_risk_score DECIMAL(5,2) NOT NULL,
                risk_level VARCHAR(20) NOT NULL,
                volatility DECIMAL(5,2),
                max_drawdown DECIMAL(5,2),
                beta DECIMAL(4,2),
                var DECIMAL(5,2),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY uk_stock_date (stock_code, date)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # 创建热点事件表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS hot_events (
                id INT AUTO_INCREMENT PRIMARY KEY,
                event_title VARCHAR(255) NOT NULL,
                keywords TEXT NOT NULL,
                start_time DATETIME NOT NULL,
                end_time DATETIME,
                affected_stocks TEXT,
                impact_scope VARCHAR(50),
                heat_score DECIMAL(5,2) NOT NULL,
                event_type VARCHAR(50),
                description TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # 创建预警记录表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS alert_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                alert_type VARCHAR(50) NOT NULL,
                alert_level VARCHAR(20) NOT NULL,
                stock_code VARCHAR(20),
                trigger_condition TEXT NOT NULL,
                trigger_value DECIMAL(5,2),
                threshold_value DECIMAL(5,2),
                message TEXT,
                status VARCHAR(20) DEFAULT 'pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                resolved_at DATETIME,
                resolved_by VARCHAR(100)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            
            # 插入社交媒体数据
            for data in social_media_data:
                cursor.execute("""
                INSERT INTO social_media (id, source, platform, content, user_id, timestamp, likes, comments, shares)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE
                source=VALUES(source), platform=VALUES(platform), content=VALUES(content), user_id=VALUES(user_id),
                timestamp=VALUES(timestamp), likes=VALUES(likes), comments=VALUES(comments), shares=VALUES(shares);
                """, (data['id'], data['source'], data['platform'], data['content'], data['user_id'], 
                      datetime.fromisoformat(data['timestamp']), data['likes'], data['comments'], data['shares']))
            
            # 插入新闻数据
            for data in news_data:
                cursor.execute("""
                INSERT INTO news (id, source, platform, title, content, author, timestamp, url)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE
                source=VALUES(source), platform=VALUES(platform), title=VALUES(title), content=VALUES(content),
                author=VALUES(author), timestamp=VALUES(timestamp), url=VALUES(url);
                """, (data['id'], data['source'], data['platform'], data['title'], data['content'], 
                      data['author'], datetime.fromisoformat(data['timestamp']), data['url']))
            
            # 插入市场数据
            for data in market_data:
                cursor.execute("""
                INSERT INTO market_data (id, source, stock_code, stock_name, price, price_change, change_percent, volume, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE
                source=VALUES(source), stock_name=VALUES(stock_name), price=VALUES(price), price_change=VALUES(price_change),
                change_percent=VALUES(change_percent), volume=VALUES(volume), timestamp=VALUES(timestamp);
                """, (data['id'], data['source'], data['stock_code'], data['stock_name'], data['price'], 
                      data['change'], data['change_percent'], data['volume'], 
                      datetime.fromisoformat(data['timestamp'])))
            
            # 插入情感数据
            for data in sentiment_data:
                cursor.execute("""
                INSERT INTO sentiment_data (content, source, sentiment_score, sentiment_label, publish_time, 
                                         stock_codes, keywords, likes, comments, shares)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (data['content'], data['source'], data['sentiment_score'], data['sentiment_label'], 
                      datetime.fromisoformat(data['publish_time']), json.dumps(data['stock_codes']), 
                      json.dumps(data['keywords']), data['likes'], data['comments'], data['shares']))
            
            # 插入风险指标数据
            for data in risk_indicators_data:
                cursor.execute("""
                INSERT INTO risk_indicators (stock_code, date, market_risk_score, sentiment_risk_score, comprehensive_risk_score,
                                          risk_level, volatility, max_drawdown, beta, var)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE
                market_risk_score=VALUES(market_risk_score), sentiment_risk_score=VALUES(sentiment_risk_score),
                comprehensive_risk_score=VALUES(comprehensive_risk_score), risk_level=VALUES(risk_level),
                volatility=VALUES(volatility), max_drawdown=VALUES(max_drawdown), beta=VALUES(beta), var=VALUES(var);
                """, (data['stock_code'], data['date'], data['market_risk_score'], data['sentiment_risk_score'], 
                      data['comprehensive_risk_score'], data['risk_level'], data['volatility'], 
                      data['max_drawdown'], data['beta'], data['var']))
            
            # 插入热点事件数据
            for data in hot_events_data:
                cursor.execute("""
                INSERT INTO hot_events (event_title, keywords, start_time, end_time, affected_stocks, impact_scope,
                                     heat_score, event_type, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (data['event_title'], json.dumps(data['keywords']), 
                      datetime.fromisoformat(data['start_time']), 
                      datetime.fromisoformat(data['end_time']) if data['end_time'] else None, 
                      json.dumps(data['affected_stocks']), data['impact_scope'], 
                      data['heat_score'], data['event_type'], data['description']))
            
            # 插入预警记录数据
            for data in alert_records_data:
                cursor.execute("""
                INSERT INTO alert_records (alert_type, alert_level, stock_code, trigger_condition, trigger_value,
                                        threshold_value, message, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (data['alert_type'], data['alert_level'], data['stock_code'], data['trigger_condition'], 
                      data['trigger_value'], data['threshold_value'], data['message'], data['status']))
            
            conn.commit()
            conn.close()
            print("✓ 数据成功存储到MySQL")
        except Exception as e:
            print(f"存储数据到MySQL失败: {str(e)}")
            import traceback
            traceback.print_exc()
            print("继续使用文件存储模式")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='生成示例数据')
    parser.add_argument('--use-mysql', action='store_true', help='将数据存储到MySQL')
    args = parser.parse_args()
    generate_sample_data(use_mysql=args.use_mysql)
