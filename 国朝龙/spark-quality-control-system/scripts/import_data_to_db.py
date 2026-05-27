#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from warehouse.warehouse_manager import WarehouseManager
from config.config_manager import ConfigManager

def import_data_to_database():
    print("开始导入数据到数据库...")
    print("="*60)
    
    config_manager = ConfigManager()
    config = config_manager.config
    
    warehouse = WarehouseManager(config)
    
    data_dir = 'data'
    
    stock_info_file = os.path.join(data_dir, 'stock_info.json')
    if os.path.exists(stock_info_file):
        with open(stock_info_file, 'r', encoding='utf-8') as f:
            stock_list = json.load(f)
        
        print(f"导入股票信息：{len(stock_list)}条")
        for stock_info in stock_list:
            warehouse.insert_stock_info(stock_info)
        print("✓ 股票信息导入完成")
    
    stock_daily_file = os.path.join(data_dir, 'stock_daily.json')
    if os.path.exists(stock_daily_file):
        with open(stock_daily_file, 'r', encoding='utf-8') as f:
            daily_data = json.load(f)
        
        print(f"导入日行情数据：{len(daily_data)}条")
        for i, data in enumerate(daily_data):
            if i % 1000 == 0:
                print(f"  进度：{i}/{len(daily_data)}")
            warehouse.insert_stock_daily(data)
        print("✓ 日行情数据导入完成")
    
    sentiment_file = os.path.join(data_dir, 'sentiment_data.json')
    if os.path.exists(sentiment_file):
        with open(sentiment_file, 'r', encoding='utf-8') as f:
            sentiment_data = json.load(f)
        
        print(f"导入舆情数据：{len(sentiment_data)}条")
        for i, data in enumerate(sentiment_data):
            if i % 1000 == 0:
                print(f"  进度：{i}/{len(sentiment_data)}")
            warehouse.insert_sentiment_data(data)
        print("✓ 舆情数据导入完成")
    
    risk_file = os.path.join(data_dir, 'risk_indicators.json')
    if os.path.exists(risk_file):
        with open(risk_file, 'r', encoding='utf-8') as f:
            risk_data = json.load(f)
        
        print(f"导入风险指标：{len(risk_data)}条")
        for i, data in enumerate(risk_data):
            if i % 1000 == 0:
                print(f"  进度：{i}/{len(risk_data)}")
            warehouse.insert_risk_indicator(data)
        print("✓ 风险指标导入完成")
    
    alert_file = os.path.join(data_dir, 'alert_records.json')
    if os.path.exists(alert_file):
        with open(alert_file, 'r', encoding='utf-8') as f:
            alert_data = json.load(f)
        
        print(f"导入预警记录：{len(alert_data)}条")
        for i, data in enumerate(alert_data):
            if i % 1000 == 0:
                print(f"  进度：{i}/{len(alert_data)}")
            warehouse.insert_alert_record(data)
        print("✓ 预警记录导入完成")
    
    events_file = os.path.join(data_dir, 'hot_events.json')
    if os.path.exists(events_file):
        with open(events_file, 'r', encoding='utf-8') as f:
            events_data = json.load(f)
        
        print(f"导入热点事件：{len(events_data)}条")
        for i, data in enumerate(events_data):
            warehouse.insert_hot_event(data)
        print("✓ 热点事件导入完成")
    
    print("\n" + "="*60)
    print("数据导入完成！")
    print("="*60)
    
    warehouse.stop()

if __name__ == "__main__":
    import_data_to_database()
