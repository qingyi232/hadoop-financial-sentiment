#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import threading
import time
import json
import os
from datetime import datetime, timedelta
import sqlite3
import pymysql
from collections import defaultdict

class WarehouseManager:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        self.db_type = 'mysql'  # 默认使用MySQL
        
        try:
            # 尝试获取MySQL配置
            self.mysql_config = self.config.get('mysql')
            if not self.mysql_config:
                self.db_type = 'sqlite'
        except Exception as e:
            self.logger.warning(f"MySQL配置获取失败，将使用SQLite: {str(e)}")
            self.db_type = 'sqlite'
        
        self.connection = None
        # 不保存cursor，每次查询时创建新的cursor，避免递归使用问题
        
        if self.db_type == 'sqlite':
            self.db_path = os.path.join('data', 'warehouse', 'financial_sentiment.db')
        
        self.setup_database()
        
    def setup_database(self):
        try:
            if self.db_type == 'mysql':
                # 使用MySQL数据库
                self.logger.info(f"使用MySQL数据库: {self.mysql_config['host']}:{self.mysql_config['port']}/{self.mysql_config['database']}")
                
                # 连接MySQL
                self.connection = pymysql.connect(
                    host=self.mysql_config['host'],
                    port=self.mysql_config['port'],
                    user=self.mysql_config['user'],
                    password=self.mysql_config['password'],
                    database=self.mysql_config['database'],
                    charset=self.mysql_config['charset'],
                    autocommit=False
                )
                
                self.logger.info("成功连接到MySQL数据库")
            else:
                # 使用SQLite数据库
                self.logger.info(f"使用SQLite数据库: {self.db_path}")
                os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
                
                self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
                
                self.logger.info("成功连接到SQLite数据库")
            
            # 获取cursor
            cursor = self.connection.cursor()
            
            # 定义表结构
            tables = [
                # stock_info表
                '''
                CREATE TABLE IF NOT EXISTS stock_info (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    stock_code VARCHAR(20) UNIQUE NOT NULL,
                    stock_name VARCHAR(100) NOT NULL,
                    sector VARCHAR(50) NOT NULL,
                    market_cap REAL,
                    listing_date VARCHAR(10),
                    status VARCHAR(20) DEFAULT 'active',
                    created_at VARCHAR(30),
                    updated_at VARCHAR(30)
                )
                ''',
                
                # stock_daily表
                '''
                CREATE TABLE IF NOT EXISTS stock_daily (
                    id INT AUTO_INCREMENT PRIMARY KEY,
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
                )
                ''',
                
                # sentiment_data表
                '''
                CREATE TABLE IF NOT EXISTS sentiment_data (
                    id INT AUTO_INCREMENT PRIMARY KEY,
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
                )
                ''',
                
                # risk_indicators表
                '''
                CREATE TABLE IF NOT EXISTS risk_indicators (
                    id INT AUTO_INCREMENT PRIMARY KEY,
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
                )
                ''',
                
                # alert_records表
                '''
                CREATE TABLE IF NOT EXISTS alert_records (
                    id INT AUTO_INCREMENT PRIMARY KEY,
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
                )
                ''',
                
                # hot_events表
                '''
                CREATE TABLE IF NOT EXISTS hot_events (
                    id INT AUTO_INCREMENT PRIMARY KEY,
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
                )
                ''',
                
                # reports表
                '''
                CREATE TABLE IF NOT EXISTS reports (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    report_type VARCHAR(50) NOT NULL,
                    report_date VARCHAR(10) NOT NULL,
                    content TEXT NOT NULL,
                    generated_at VARCHAR(30) NOT NULL,
                    template VARCHAR(100) NOT NULL,
                    status VARCHAR(20) DEFAULT 'generated',
                    created_at VARCHAR(30)
                )
                '''
            ]
            
            # 执行建表语句
            for table_sql in tables:
                # SQLite需要ENGINE=InnoDB部分
                if self.db_type == 'sqlite':
                    table_sql = table_sql.replace('ENGINE=InnoDB DEFAULT CHARSET=utf8mb4', '')
                cursor.execute(table_sql)
            
            # 创建索引
            indexes = [
                'CREATE INDEX IF NOT EXISTS idx_stock_info_code ON stock_info(stock_code)',
                'CREATE INDEX IF NOT EXISTS idx_stock_info_sector ON stock_info(sector)',
                'CREATE INDEX IF NOT EXISTS idx_stock_daily_code_date ON stock_daily(stock_code, trade_date)',
                'CREATE INDEX IF NOT EXISTS idx_stock_daily_date ON stock_daily(trade_date)',
                'CREATE INDEX IF NOT EXISTS idx_sentiment_time ON sentiment_data(publish_time)',
                'CREATE INDEX IF NOT EXISTS idx_sentiment_score ON sentiment_data(sentiment_score)',
                'CREATE INDEX IF NOT EXISTS idx_risk_code_date ON risk_indicators(stock_code, date)',
                'CREATE INDEX IF NOT EXISTS idx_risk_level ON risk_indicators(risk_level)',
                'CREATE INDEX IF NOT EXISTS idx_alert_status ON alert_records(status)',
                'CREATE INDEX IF NOT EXISTS idx_alert_level ON alert_records(alert_level)',
                'CREATE INDEX IF NOT EXISTS idx_events_time ON hot_events(start_time)'
            ]
            
            for index_sql in indexes:
                cursor.execute(index_sql)
            
            # 提交事务
            self.connection.commit()
            self.logger.info("数据仓库初始化成功")
            
        except Exception as e:
            self.logger.error(f"数据仓库初始化失败: {str(e)}")
            # 如果MySQL连接失败，降级到SQLite
            if self.db_type == 'mysql':
                self.logger.warning("MySQL初始化失败，尝试降级到SQLite")
                self.db_type = 'sqlite'
                self.db_path = os.path.join('data', 'warehouse', 'financial_sentiment.db')
                self.setup_database()
            
    def start(self):
        self.running = True
        self.logger.info("启动数据仓库与OLAP分析模块...")
        
        self.ingestion_thread = threading.Thread(
            target=self.run_ingestion,
            daemon=True
        )
        self.ingestion_thread.start()
        
        self.logger.info("数据仓库与OLAP分析模块启动完成")
        
    def stop(self):
        self.running = False
        self.logger.info("停止数据仓库与OLAP分析模块...")
        
        if self.connection:
            self.connection.close()
            
    def run_ingestion(self):
        while self.running:
            try:
                time.sleep(600)
                
            except Exception as e:
                self.logger.error(f"数据入库错误: {str(e)}")
                
    def insert_stock_info(self, stock_info):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    INSERT INTO stock_info 
                    (stock_code, stock_name, sector, market_cap, listing_date, status, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    stock_name = VALUES(stock_name),
                    sector = VALUES(sector),
                    market_cap = VALUES(market_cap),
                    listing_date = VALUES(listing_date),
                    status = VALUES(status),
                    updated_at = VALUES(updated_at)
                '''
                params = (
                    stock_info['stock_code'],
                    stock_info['stock_name'],
                    stock_info['sector'],
                    stock_info.get('market_cap', 0),
                    stock_info.get('listing_date', ''),
                    stock_info.get('status', 'active'),
                    datetime.now().isoformat(),
                    datetime.now().isoformat()
                )
            else:
                query = '''
                    INSERT OR REPLACE INTO stock_info 
                    (stock_code, stock_name, sector, market_cap, listing_date, status, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                '''
                params = (
                    stock_info['stock_code'],
                    stock_info['stock_name'],
                    stock_info['sector'],
                    stock_info.get('market_cap', 0),
                    stock_info.get('listing_date', ''),
                    stock_info.get('status', 'active'),
                    datetime.now().isoformat(),
                    datetime.now().isoformat()
                )
            
            cursor.execute(query, params)
            self.connection.commit()
            return True
        except Exception as e:
            self.logger.error(f"插入股票信息失败: {str(e)}")
            return False
            
    def insert_stock_daily(self, daily_data):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    INSERT INTO stock_daily 
                    (stock_code, trade_date, open_price, close_price, high_price, low_price, 
                     volume, turnover, change_percent, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    open_price = VALUES(open_price),
                    close_price = VALUES(close_price),
                    high_price = VALUES(high_price),
                    low_price = VALUES(low_price),
                    volume = VALUES(volume),
                    turnover = VALUES(turnover),
                    change_percent = VALUES(change_percent)
                '''
                params = (
                    daily_data['stock_code'],
                    daily_data['trade_date'],
                    daily_data['open_price'],
                    daily_data['close_price'],
                    daily_data['high_price'],
                    daily_data['low_price'],
                    daily_data['volume'],
                    daily_data.get('turnover', 0),
                    daily_data.get('change_percent', 0),
                    datetime.now().isoformat()
                )
            else:
                query = '''
                    INSERT OR REPLACE INTO stock_daily 
                    (stock_code, trade_date, open_price, close_price, high_price, low_price, 
                     volume, turnover, change_percent, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                '''
                params = (
                    daily_data['stock_code'],
                    daily_data['trade_date'],
                    daily_data['open_price'],
                    daily_data['close_price'],
                    daily_data['high_price'],
                    daily_data['low_price'],
                    daily_data['volume'],
                    daily_data.get('turnover', 0),
                    daily_data.get('change_percent', 0),
                    datetime.now().isoformat()
                )
            
            cursor.execute(query, params)
            self.connection.commit()
            return True
        except Exception as e:
            self.logger.error(f"插入日行情数据失败: {str(e)}")
            return False
            
    def insert_sentiment_data(self, sentiment_data):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    INSERT INTO sentiment_data 
                    (content, source, sentiment_score, sentiment_label, publish_time, 
                     stock_codes, keywords, likes, comments, shares, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                '''
                params = (
                    sentiment_data['content'],
                    sentiment_data['source'],
                    sentiment_data['sentiment_score'],
                    sentiment_data['sentiment_label'],
                    sentiment_data['publish_time'],
                    json.dumps(sentiment_data.get('stock_codes', []), ensure_ascii=False),
                    json.dumps(sentiment_data.get('keywords', []), ensure_ascii=False),
                    sentiment_data.get('likes', 0),
                    sentiment_data.get('comments', 0),
                    sentiment_data.get('shares', 0),
                    datetime.now().isoformat()
                )
            else:
                query = '''
                    INSERT INTO sentiment_data 
                    (content, source, sentiment_score, sentiment_label, publish_time, 
                     stock_codes, keywords, likes, comments, shares, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                '''
                params = (
                    sentiment_data['content'],
                    sentiment_data['source'],
                    sentiment_data['sentiment_score'],
                    sentiment_data['sentiment_label'],
                    sentiment_data['publish_time'],
                    json.dumps(sentiment_data.get('stock_codes', []), ensure_ascii=False),
                    json.dumps(sentiment_data.get('keywords', []), ensure_ascii=False),
                    sentiment_data.get('likes', 0),
                    sentiment_data.get('comments', 0),
                    sentiment_data.get('shares', 0),
                    datetime.now().isoformat()
                )
            
            cursor.execute(query, params)
            self.connection.commit()
            return True
        except Exception as e:
            self.logger.error(f"插入舆情数据失败: {str(e)}")
            return False
            
    def insert_risk_indicator(self, risk_data):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    INSERT INTO risk_indicators 
                    (stock_code, date, market_risk_score, sentiment_risk_score, comprehensive_risk_score,
                     risk_level, volatility, max_drawdown, beta, var, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    market_risk_score = VALUES(market_risk_score),
                    sentiment_risk_score = VALUES(sentiment_risk_score),
                    comprehensive_risk_score = VALUES(comprehensive_risk_score),
                    risk_level = VALUES(risk_level),
                    volatility = VALUES(volatility),
                    max_drawdown = VALUES(max_drawdown),
                    beta = VALUES(beta),
                    var = VALUES(var)
                '''
                params = (
                    risk_data['stock_code'],
                    risk_data['date'],
                    risk_data['market_risk_score'],
                    risk_data['sentiment_risk_score'],
                    risk_data['comprehensive_risk_score'],
                    risk_data['risk_level'],
                    risk_data.get('volatility', 0),
                    risk_data.get('max_drawdown', 0),
                    risk_data.get('beta', 0),
                    risk_data.get('var', 0),
                    datetime.now().isoformat()
                )
            else:
                query = '''
                    INSERT OR REPLACE INTO risk_indicators 
                    (stock_code, date, market_risk_score, sentiment_risk_score, comprehensive_risk_score,
                     risk_level, volatility, max_drawdown, beta, var, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                '''
                params = (
                    risk_data['stock_code'],
                    risk_data['date'],
                    risk_data['market_risk_score'],
                    risk_data['sentiment_risk_score'],
                    risk_data['comprehensive_risk_score'],
                    risk_data['risk_level'],
                    risk_data.get('volatility', 0),
                    risk_data.get('max_drawdown', 0),
                    risk_data.get('beta', 0),
                    risk_data.get('var', 0),
                    datetime.now().isoformat()
                )
            
            cursor.execute(query, params)
            self.connection.commit()
            return True
        except Exception as e:
            self.logger.error(f"插入风险指标失败: {str(e)}")
            return False
            
    def insert_alert_record(self, alert_data):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    INSERT INTO alert_records 
                    (alert_type, alert_level, stock_code, trigger_condition, trigger_value, 
                     threshold_value, message, status, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                '''
                params = (
                    alert_data['alert_type'],
                    alert_data['alert_level'],
                    alert_data.get('stock_code', ''),
                    alert_data['trigger_condition'],
                    alert_data.get('trigger_value', 0),
                    alert_data.get('threshold_value', 0),
                    alert_data.get('message', ''),
                    alert_data.get('status', 'pending'),
                    datetime.now().isoformat()
                )
            else:
                query = '''
                    INSERT INTO alert_records 
                    (alert_type, alert_level, stock_code, trigger_condition, trigger_value, 
                     threshold_value, message, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                '''
                params = (
                    alert_data['alert_type'],
                    alert_data['alert_level'],
                    alert_data.get('stock_code', ''),
                    alert_data['trigger_condition'],
                    alert_data.get('trigger_value', 0),
                    alert_data.get('threshold_value', 0),
                    alert_data.get('message', ''),
                    alert_data.get('status', 'pending'),
                    datetime.now().isoformat()
                )
            
            cursor.execute(query, params)
            self.connection.commit()
            return cursor.lastrowid
        except Exception as e:
            self.logger.error(f"插入预警记录失败: {str(e)}")
            return False
            
    def insert_hot_event(self, event_data):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    INSERT INTO hot_events 
                    (event_title, keywords, start_time, end_time, affected_stocks, impact_scope,
                     heat_score, event_type, description, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                '''
                params = (
                    event_data['event_title'],
                    json.dumps(event_data['keywords'], ensure_ascii=False),
                    event_data['start_time'],
                    event_data.get('end_time', ''),
                    json.dumps(event_data.get('affected_stocks', []), ensure_ascii=False),
                    event_data.get('impact_scope', ''),
                    event_data['heat_score'],
                    event_data.get('event_type', ''),
                    event_data.get('description', ''),
                    datetime.now().isoformat()
                )
            else:
                query = '''
                    INSERT INTO hot_events 
                    (event_title, keywords, start_time, end_time, affected_stocks, impact_scope,
                     heat_score, event_type, description, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                '''
                params = (
                    event_data['event_title'],
                    json.dumps(event_data['keywords'], ensure_ascii=False),
                    event_data['start_time'],
                    event_data.get('end_time', ''),
                    json.dumps(event_data.get('affected_stocks', []), ensure_ascii=False),
                    event_data.get('impact_scope', ''),
                    event_data['heat_score'],
                    event_data.get('event_type', ''),
                    event_data.get('description', ''),
                    datetime.now().isoformat()
                )
            
            cursor.execute(query, params)
            self.connection.commit()
            return cursor.lastrowid
        except Exception as e:
            self.logger.error(f"插入热点事件失败: {str(e)}")
            return False
            
    def get_all_stocks(self):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 统一使用相同的SQL查询，根据数据库类型自动处理
            query = 'SELECT stock_code, stock_name, sector, market_cap FROM stock_info WHERE status = "active"'
            cursor.execute(query)
            results = cursor.fetchall()
            return [
                {
                    'stock_code': row[0],
                    'stock_name': row[1],
                    'sector': row[2],
                    'market_cap': row[3] if len(row) > 3 else 0
                }
                for row in results
            ]
        except Exception as e:
            self.logger.error(f"获取股票列表失败: {str(e)}")
            return []
            
    def get_stock_daily_data(self, stock_code, days=30):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    SELECT trade_date, open_price, close_price, high_price, low_price, volume, change_percent
                    FROM stock_daily
                    WHERE stock_code = %s
                    ORDER BY trade_date DESC
                    LIMIT %s
                '''
                params = (stock_code, days)
            else:
                query = '''
                    SELECT trade_date, open_price, close_price, high_price, low_price, volume, change_percent
                    FROM stock_daily
                    WHERE stock_code = ?
                    ORDER BY trade_date DESC
                    LIMIT ?
                '''
                params = (stock_code, days)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            # 添加tuple index out of range防护
            daily_data_list = []
            for row in results:
                if len(row) >= 7:
                    daily_data_list.append({
                        'trade_date': row[0],
                        'open_price': row[1],
                        'close_price': row[2],
                        'high_price': row[3],
                        'low_price': row[4],
                        'volume': row[5],
                        'change_percent': row[6]
                    })
            
            return daily_data_list
        except Exception as e:
            self.logger.error(f"获取日行情数据失败: {str(e)}")
            return []
            
    def get_sentiment_data(self, stock_code=None, start_date=None, end_date=None, limit=100):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 构建查询语句
            query = 'SELECT content, source, sentiment_score, sentiment_label, publish_time, stock_codes FROM sentiment_data WHERE 1=1'
            params = []
            
            if stock_code:
                if self.db_type == 'mysql':
                    query += ' AND stock_codes LIKE %s'
                else:
                    query += ' AND stock_codes LIKE ?'
                params.append(f'%{stock_code}%')
                
            if start_date:
                if self.db_type == 'mysql':
                    query += ' AND publish_time >= %s'
                else:
                    query += ' AND publish_time >= ?'
                params.append(start_date)
                
            if end_date:
                if self.db_type == 'mysql':
                    query += ' AND publish_time <= %s'
                else:
                    query += ' AND publish_time <= ?'
                params.append(end_date)
                
            if self.db_type == 'mysql':
                query += ' ORDER BY publish_time DESC LIMIT %s'
            else:
                query += ' ORDER BY publish_time DESC LIMIT ?'
            params.append(limit)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            sentiment_data_list = []
            for row in results:
                if len(row) >= 6:
                    sentiment_data_list.append({
                        'content': row[0],
                        'source': row[1],
                        'sentiment_score': row[2],
                        'sentiment_label': row[3],
                        'publish_time': row[4],
                        'stock_codes': json.loads(row[5]) if row[5] else []
                    })
            
            return sentiment_data_list
        except Exception as e:
            self.logger.error(f"获取舆情数据失败: {str(e)}")
            return []
            
    def get_risk_indicators(self, stock_code, days=30):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    SELECT date, market_risk_score, sentiment_risk_score, comprehensive_risk_score,
                           risk_level, volatility, max_drawdown, beta, var
                    FROM risk_indicators
                    WHERE stock_code = %s
                    ORDER BY date DESC
                    LIMIT %s
                '''
                params = (stock_code, days)
            else:
                query = '''
                    SELECT date, market_risk_score, sentiment_risk_score, comprehensive_risk_score,
                           risk_level, volatility, max_drawdown, beta, var
                    FROM risk_indicators
                    WHERE stock_code = ?
                    ORDER BY date DESC
                    LIMIT ?
                '''
                params = (stock_code, days)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            risk_indicators_list = []
            for row in results:
                if len(row) >= 9:
                    risk_indicators_list.append({
                        'date': row[0],
                        'market_risk_score': row[1],
                        'sentiment_risk_score': row[2],
                        'comprehensive_risk_score': row[3],
                        'risk_level': row[4],
                        'volatility': row[5],
                        'max_drawdown': row[6],
                        'beta': row[7],
                        'var': row[8]
                    })
            
            return risk_indicators_list
        except Exception as e:
            self.logger.error(f"获取风险指标失败: {str(e)}")
            return []
            
    def get_alert_records(self, status=None, alert_level=None, limit=50):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 构建查询语句
            query = 'SELECT id, alert_type, alert_level, stock_code, trigger_condition, message, status, created_at FROM alert_records WHERE 1=1'
            params = []
            
            if status:
                if self.db_type == 'mysql':
                    query += ' AND status = %s'
                else:
                    query += ' AND status = ?'
                params.append(status)
                
            if alert_level:
                if self.db_type == 'mysql':
                    query += ' AND alert_level = %s'
                else:
                    query += ' AND alert_level = ?'
                params.append(alert_level)
                
            if self.db_type == 'mysql':
                query += ' ORDER BY created_at DESC LIMIT %s'
            else:
                query += ' ORDER BY created_at DESC LIMIT ?'
            params.append(limit)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            alert_records_list = []
            for row in results:
                if len(row) >= 8:
                    alert_records_list.append({
                        'id': row[0],
                        'alert_type': row[1],
                        'alert_level': row[2],
                        'stock_code': row[3],
                        'trigger_condition': row[4],
                        'message': row[5],
                        'status': row[6],
                        'created_at': row[7]
                    })
            
            return alert_records_list
        except Exception as e:
            self.logger.error(f"获取预警记录失败: {str(e)}")
            return []
            
    def get_hot_events(self, limit=20):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    SELECT event_title, keywords, start_time, end_time, affected_stocks, impact_scope, heat_score, event_type
                    FROM hot_events
                    ORDER BY heat_score DESC, start_time DESC
                    LIMIT %s
                '''
                params = (limit,)
            else:
                query = '''
                    SELECT event_title, keywords, start_time, end_time, affected_stocks, impact_scope, heat_score, event_type
                    FROM hot_events
                    ORDER BY heat_score DESC, start_time DESC
                    LIMIT ?
                '''
                params = (limit,)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            hot_events_list = []
            for row in results:
                if len(row) >= 8:
                    hot_events_list.append({
                        'event_title': row[0],
                        'keywords': json.loads(row[1]) if row[1] else [],
                        'start_time': row[2],
                        'end_time': row[3],
                        'affected_stocks': json.loads(row[4]) if row[4] else [],
                        'impact_scope': row[5],
                        'heat_score': row[6],
                        'event_type': row[7]
                    })
            
            return hot_events_list
        except Exception as e:
            self.logger.error(f"获取热点事件失败: {str(e)}")
            return []
            
    def update_alert_status(self, alert_id, status, resolved_by=None):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    UPDATE alert_records 
                    SET status = %s, resolved_at = %s, resolved_by = %s
                    WHERE id = %s
                '''
                params = (status, datetime.now().isoformat(), resolved_by, alert_id)
            else:
                query = '''
                    UPDATE alert_records 
                    SET status = ?, resolved_at = ?, resolved_by = ?
                    WHERE id = ?
                '''
                params = (status, datetime.now().isoformat(), resolved_by, alert_id)
            
            cursor.execute(query, params)
            self.connection.commit()
            return True
        except Exception as e:
            self.logger.error(f"更新预警状态失败: {str(e)}")
            return False
            
    def get_sentiment_summary_by_date(self, date):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    SELECT 
                        COUNT(*) as total,
                        AVG(sentiment_score) as avg_score,
                        SUM(CASE WHEN sentiment_label = 'positive' THEN 1 ELSE 0 END) as positive_count,
                        SUM(CASE WHEN sentiment_label = 'negative' THEN 1 ELSE 0 END) as negative_count,
                        SUM(CASE WHEN sentiment_label = 'neutral' THEN 1 ELSE 0 END) as neutral_count
                    FROM sentiment_data
                    WHERE DATE(publish_time) = %s
                '''
                params = (date,)
            else:
                query = '''
                    SELECT 
                        COUNT(*) as total,
                        AVG(sentiment_score) as avg_score,
                        SUM(CASE WHEN sentiment_label = 'positive' THEN 1 ELSE 0 END) as positive_count,
                        SUM(CASE WHEN sentiment_label = 'negative' THEN 1 ELSE 0 END) as negative_count,
                        SUM(CASE WHEN sentiment_label = 'neutral' THEN 1 ELSE 0 END) as neutral_count
                    FROM sentiment_data
                    WHERE DATE(publish_time) = ?
                '''
                params = (date,)
            
            cursor.execute(query, params)
            result = cursor.fetchone()
            
            return {
                'date': date,
                'total_count': result[0],
                'avg_sentiment_score': result[1] if result[1] else 0,
                'positive_count': result[2],
                'negative_count': result[3],
                'neutral_count': result[4]
            }
        except Exception as e:
            self.logger.error(f"获取舆情摘要失败: {str(e)}")
            return {}
            
    def get_risk_summary_by_date(self, date):
        try:
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    SELECT 
                        COUNT(*) as total,
                        AVG(comprehensive_risk_score) as avg_risk,
                        SUM(CASE WHEN risk_level = 'high' THEN 1 ELSE 0 END) as high_count,
                        SUM(CASE WHEN risk_level = 'medium' THEN 1 ELSE 0 END) as medium_count,
                        SUM(CASE WHEN risk_level = 'low' THEN 1 ELSE 0 END) as low_count
                    FROM risk_indicators
                    WHERE date = %s
                '''
                params = (date,)
            else:
                query = '''
                    SELECT 
                        COUNT(*) as total,
                        AVG(comprehensive_risk_score) as avg_risk,
                        SUM(CASE WHEN risk_level = 'high' THEN 1 ELSE 0 END) as high_count,
                        SUM(CASE WHEN risk_level = 'medium' THEN 1 ELSE 0 END) as medium_count,
                        SUM(CASE WHEN risk_level = 'low' THEN 1 ELSE 0 END) as low_count
                    FROM risk_indicators
                    WHERE date = ?
                '''
                params = (date,)
            
            # 获取新的cursor
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            result = cursor.fetchone()
            
            return {
                'date': date,
                'total_count': result[0],
                'avg_risk_score': result[1] if result[1] else 0,
                'high_count': result[2],
                'medium_count': result[3],
                'low_count': result[4]
            }
        except Exception as e:
            self.logger.error(f"获取风险摘要失败: {str(e)}")
            return {}
            
    def get_sector_risk_distribution(self):
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 统一使用相同的SQL查询，根据数据库类型自动处理
            query = '''
                SELECT 
                    s.sector,
                    COUNT(DISTINCT r.stock_code) as stock_count,
                    AVG(r.comprehensive_risk_score) as avg_risk
                FROM stock_info s
                LEFT JOIN risk_indicators r ON s.stock_code = r.stock_code
                    AND r.date = (SELECT MAX(date) FROM risk_indicators WHERE stock_code = s.stock_code)
                WHERE s.status = 'active'
                GROUP BY s.sector
                ORDER BY avg_risk DESC
            '''
            cursor.execute(query)
            results = cursor.fetchall()
            
            return [
                {
                    'sector': row[0],
                    'stock_count': row[1],
                    'avg_risk_score': row[2] if row[2] else 0
                }
                for row in results
            ]
        except Exception as e:
            self.logger.error(f"获取行业风险分布失败: {str(e)}")
            return []
            
    def store_report(self, report_data):
        """存储生成的报告"""
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    INSERT INTO reports (title, report_type, report_date, content, generated_at, template, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                '''
                params = (
                    report_data['title'],
                    report_data['report_type'],
                    report_data['report_date'],
                    json.dumps(report_data['content']),
                    report_data['generated_at'],
                    report_data['template'],
                    datetime.now().isoformat()
                )
            else:
                query = '''
                    INSERT INTO reports (title, report_type, report_date, content, generated_at, template, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                '''
                params = (
                    report_data['title'],
                    report_data['report_type'],
                    report_data['report_date'],
                    json.dumps(report_data['content']),
                    report_data['generated_at'],
                    report_data['template'],
                    datetime.now().isoformat()
                )
            
            cursor.execute(query, params)
            self.connection.commit()
            self.logger.info(f"报告已存储: {report_data['title']}")
            return True
        except Exception as e:
            self.logger.error(f"存储报告失败: {str(e)}")
            return False
            
    def get_historical_reports(self, limit=100, offset=0):
        """获取历史报告列表"""
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    SELECT id, title, report_type, report_date, generated_at, template, created_at
                    FROM reports
                    ORDER BY created_at DESC
                    LIMIT %s OFFSET %s
                '''
                params = (limit, offset)
            else:
                query = '''
                    SELECT id, title, report_type, report_date, generated_at, template, created_at
                    FROM reports
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                '''
                params = (limit, offset)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            return [
                {
                    'id': row[0],
                    'title': row[1],
                    'report_type': row[2],
                    'date': row[3],
                    'generated_at': row[4],
                    'template': row[5],
                    'created_at': row[6]
                }
                for row in results
            ]
        except Exception as e:
            self.logger.error(f"获取历史报告失败: {str(e)}")
            return []
            
    def get_report_by_id(self, report_id):
        """根据ID获取报告详情"""
        try:
            # 获取新的cursor
            cursor = self.connection.cursor()
            
            # 根据数据库类型选择占位符
            if self.db_type == 'mysql':
                query = '''
                    SELECT * FROM reports WHERE id = %s
                '''
                params = (report_id,)
            else:
                query = '''
                    SELECT * FROM reports WHERE id = ?
                '''
                params = (report_id,)
            
            cursor.execute(query, params)
            result = cursor.fetchone()
            
            if result:
                return {
                    'id': result[0],
                    'title': result[1],
                    'report_type': result[2],
                    'report_date': result[3],
                    'content': json.loads(result[4]),
                    'generated_at': result[5],
                    'template': result[6],
                    'status': result[7],
                    'created_at': result[8]
                }
            return None
        except Exception as e:
            self.logger.error(f"获取报告详情失败: {str(e)}")
            return None
