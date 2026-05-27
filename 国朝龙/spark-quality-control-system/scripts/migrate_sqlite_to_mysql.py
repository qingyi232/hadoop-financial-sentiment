#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import sqlite3
import pymysql
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config.config_manager import ConfigManager

def migrate_data():
    print("开始将SQLite数据迁移到MySQL...")
    
    # 1. 连接SQLite数据库
    sqlite_db_path = os.path.join(BASE_DIR, 'data', 'warehouse', 'financial_sentiment.db')
    sqlite_conn = sqlite3.connect(sqlite_db_path)
    sqlite_cursor = sqlite_conn.cursor()
    
    print(f"✓ 成功连接到SQLite数据库: {sqlite_db_path}")
    
    # 2. 连接MySQL数据库
    config_manager = ConfigManager()
    mysql_config = config_manager.get('mysql')
    
    mysql_conn = pymysql.connect(
        host=mysql_config['host'],
        port=mysql_config['port'],
        user=mysql_config['user'],
        password=mysql_config['password'],
        charset=mysql_config['charset']
    )
    mysql_cursor = mysql_conn.cursor()
    
    print(f"✓ 成功连接到MySQL服务器: {mysql_config['host']}:{mysql_config['port']}")
    
    # 3. 创建MySQL数据库
    mysql_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {mysql_config['database']} CHARACTER SET {mysql_config['charset']}")
    mysql_cursor.execute(f"USE {mysql_config['database']}")
    
    print(f"✓ 成功创建/使用数据库: {mysql_config['database']}")
    
    # 4. 创建MySQL表结构
    create_tables(mysql_cursor)
    
    # 5. 迁移数据
    
    # 迁移stock_info表
    print("迁移stock_info表...")
    sqlite_cursor.execute("SELECT * FROM stock_info")
    stock_info_data = sqlite_cursor.fetchall()
    
    for row in stock_info_data:
        mysql_cursor.execute('''
            INSERT OR REPLACE INTO stock_info 
            (id, stock_code, stock_name, sector, market_cap, listing_date, status, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', row)
    
    print(f"✓ 迁移了 {len(stock_info_data)} 条stock_info记录")
    
    # 迁移stock_daily表
    print("迁移stock_daily表...")
    sqlite_cursor.execute("SELECT * FROM stock_daily")
    stock_daily_data = sqlite_cursor.fetchall()
    
    for row in stock_daily_data:
        mysql_cursor.execute('''
            INSERT OR REPLACE INTO stock_daily 
            (id, stock_code, trade_date, open_price, close_price, high_price, low_price, volume, turnover, change_percent, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', row)
    
    print(f"✓ 迁移了 {len(stock_daily_data)} 条stock_daily记录")
    
    # 迁移sentiment_data表
    print("迁移sentiment_data表...")
    sqlite_cursor.execute("SELECT * FROM sentiment_data")
    sentiment_data = sqlite_cursor.fetchall()
    
    for row in sentiment_data:
        mysql_cursor.execute('''
            INSERT INTO sentiment_data 
            (id, content, source, sentiment_score, sentiment_label, publish_time, stock_codes, keywords, likes, comments, shares, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', row)
    
    print(f"✓ 迁移了 {len(sentiment_data)} 条sentiment_data记录")
    
    # 迁移risk_indicators表
    print("迁移risk_indicators表...")
    sqlite_cursor.execute("SELECT * FROM risk_indicators")
    risk_indicators_data = sqlite_cursor.fetchall()
    
    for row in risk_indicators_data:
        mysql_cursor.execute('''
            INSERT OR REPLACE INTO risk_indicators 
            (id, stock_code, date, market_risk_score, sentiment_risk_score, comprehensive_risk_score, risk_level, volatility, max_drawdown, beta, var, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', row)
    
    print(f"✓ 迁移了 {len(risk_indicators_data)} 条risk_indicators记录")
    
    # 迁移alert_records表
    print("迁移alert_records表...")
    sqlite_cursor.execute("SELECT * FROM alert_records")
    alert_records_data = sqlite_cursor.fetchall()
    
    for row in alert_records_data:
        mysql_cursor.execute('''
            INSERT INTO alert_records 
            (id, alert_type, alert_level, stock_code, trigger_condition, trigger_value, threshold_value, message, status, created_at, resolved_at, resolved_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', row)
    
    print(f"✓ 迁移了 {len(alert_records_data)} 条alert_records记录")
    
    # 迁移hot_events表
    print("迁移hot_events表...")
    sqlite_cursor.execute("SELECT * FROM hot_events")
    hot_events_data = sqlite_cursor.fetchall()
    
    for row in hot_events_data:
        mysql_cursor.execute('''
            INSERT INTO hot_events 
            (id, event_title, keywords, start_time, end_time, affected_stocks, impact_scope, heat_score, event_type, description, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', row)
    
    print(f"✓ 迁移了 {len(hot_events_data)} 条hot_events记录")
    
    # 迁移reports表
    print("迁移reports表...")
    sqlite_cursor.execute("SELECT * FROM reports")
    reports_data = sqlite_cursor.fetchall()
    
    for row in reports_data:
        mysql_cursor.execute('''
            INSERT INTO reports 
            (id, title, report_type, report_date, content, generated_at, template, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', row)
    
    print(f"✓ 迁移了 {len(reports_data)} 条reports记录")
    
    # 6. 提交事务
    mysql_conn.commit()
    
    # 7. 关闭连接
    sqlite_cursor.close()
    sqlite_conn.close()
    
    mysql_cursor.close()
    mysql_conn.close()
    
    print("\n✓ 数据迁移完成！所有SQLite数据已成功导入到MySQL数据库中。")
    print(f"\nMySQL数据库信息：")
    print(f"  主机: {mysql_config['host']}")
    print(f"  端口: {mysql_config['port']}")
    print(f"  数据库: {mysql_config['database']}")
    print(f"  用户名: {mysql_config['user']}")

def create_tables(mysql_cursor):
    """创建MySQL表结构"""
    
    tables = [
        # stock_info表
        '''
        CREATE TABLE IF NOT EXISTS stock_info (
            id INT AUTO_INCREMENT PRIMARY KEY,
            stock_code VARCHAR(20) UNIQUE NOT NULL,
            stock_name VARCHAR(100) NOT NULL,
            sector VARCHAR(50) NOT NULL,
            market_cap DECIMAL(20,2),
            listing_date VARCHAR(10),
            status VARCHAR(20) DEFAULT 'active',
            created_at VARCHAR(30),
            updated_at VARCHAR(30)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        ''',
        
        # stock_daily表
        '''
        CREATE TABLE IF NOT EXISTS stock_daily (
            id INT AUTO_INCREMENT PRIMARY KEY,
            stock_code VARCHAR(20) NOT NULL,
            trade_date VARCHAR(10) NOT NULL,
            open_price DECIMAL(10,2) NOT NULL,
            close_price DECIMAL(10,2) NOT NULL,
            high_price DECIMAL(10,2) NOT NULL,
            low_price DECIMAL(10,2) NOT NULL,
            volume BIGINT NOT NULL,
            turnover DECIMAL(20,2),
            change_percent DECIMAL(5,2),
            created_at VARCHAR(30),
            UNIQUE(stock_code, trade_date)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        ''',
        
        # sentiment_data表
        '''
        CREATE TABLE IF NOT EXISTS sentiment_data (
            id INT AUTO_INCREMENT PRIMARY KEY,
            content TEXT NOT NULL,
            source VARCHAR(50) NOT NULL,
            sentiment_score DECIMAL(4,2) NOT NULL,
            sentiment_label VARCHAR(20) NOT NULL,
            publish_time VARCHAR(30) NOT NULL,
            stock_codes TEXT,
            keywords TEXT,
            likes INT DEFAULT 0,
            comments INT DEFAULT 0,
            shares INT DEFAULT 0,
            created_at VARCHAR(30)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        ''',
        
        # risk_indicators表
        '''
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
            created_at VARCHAR(30),
            UNIQUE(stock_code, date)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        ''',
        
        # alert_records表
        '''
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
            created_at VARCHAR(30),
            resolved_at VARCHAR(30),
            resolved_by VARCHAR(100)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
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
            heat_score DECIMAL(5,2) NOT NULL,
            event_type VARCHAR(50),
            description TEXT,
            created_at VARCHAR(30)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        '''
    ]
    
    for table_sql in tables:
        mysql_cursor.execute(table_sql)
    
    print("✓ 成功创建所有MySQL表结构")

if __name__ == "__main__":
    migrate_data()
