#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
import logging
import threading
import time
from datetime import datetime
from kafka import KafkaProducer, KafkaConsumer
from confluent_kafka import Producer, Consumer
import requests

class DataCollector:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        self.kafka_producer = None
        self.kafka_consumers = {}
        self.collectors = {}
        
        self.setup_kafka()
        
    def setup_kafka(self):
        bootstrap_servers = self.config.get('kafka.bootstrap_servers', 'localhost:9092')
        
        try:
            self.kafka_producer = KafkaProducer(
                bootstrap_servers=bootstrap_servers,
                value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode('utf-8')
            )
            self.logger.info(f"Kafka生产者连接成功: {bootstrap_servers}")
        except Exception as e:
            self.logger.error(f"Kafka生产者连接失败: {str(e)}")
            
    def start(self):
        self.running = True
        self.logger.info("启动数据采集模块...")
        
        self.collectors['social_media'] = threading.Thread(
            target=self.collect_social_media_data,
            daemon=True
        )
        self.collectors['news'] = threading.Thread(
            target=self.collect_news_data,
            daemon=True
        )
        self.collectors['market'] = threading.Thread(
            target=self.collect_market_data,
            daemon=True
        )
        
        for collector in self.collectors.values():
            collector.start()
            
        self.logger.info("数据采集模块启动完成")
        
    def stop(self):
        self.running = False
        self.logger.info("停止数据采集模块...")
        
        if self.kafka_producer:
            self.kafka_producer.close()
            
        for consumer in self.kafka_consumers.values():
            consumer.close()
            
    def collect_social_media_data(self):
        topic = self.config.get('kafka.topics.social_media', 'social_media_data')
        
        while self.running:
            try:
                data = self.fetch_social_media_data()
                
                if data:
                    for item in data:
                        self.kafka_producer.send(topic, value=item)
                        
                self.logger.info(f"社交媒体数据采集完成，采集数量: {len(data) if data else 0}")
                
            except Exception as e:
                self.logger.error(f"社交媒体数据采集错误: {str(e)}")
                
            time.sleep(60)
            
    def collect_news_data(self):
        topic = self.config.get('kafka.topics.news', 'news_data')
        
        while self.running:
            try:
                data = self.fetch_news_data()
                
                if data:
                    for item in data:
                        self.kafka_producer.send(topic, value=item)
                        
                self.logger.info(f"新闻数据采集完成，采集数量: {len(data) if data else 0}")
                
            except Exception as e:
                self.logger.error(f"新闻数据采集错误: {str(e)}")
                
            time.sleep(300)
            
    def collect_market_data(self):
        topic = self.config.get('kafka.topics.market_data', 'market_data')
        
        while self.running:
            try:
                data = self.fetch_market_data()
                
                if data:
                    for item in data:
                        self.kafka_producer.send(topic, value=item)
                        
                self.logger.info(f"市场数据采集完成，采集数量: {len(data) if data else 0}")
                
            except Exception as e:
                self.logger.error(f"市场数据采集错误: {str(e)}")
                
            time.sleep(30)
            
    def fetch_social_media_data(self):
        data = []
        
        try:
            keywords = ['股票', '基金', '投资', '金融', '市场', 'A股', '港股', '美股']
            
            for keyword in keywords:
                for i in range(5):
                    item = {
                        'id': f'social_{int(time.time())}_{i}',
                        'source': 'social_media',
                        'platform': 'weibo',
                        'content': f'关于{keyword}的讨论内容示例 {i}',
                        'user_id': f'user_{i}',
                        'timestamp': datetime.now().isoformat(),
                        'likes': int(time.time() % 1000),
                        'comments': int(time.time() % 500),
                        'shares': int(time.time() % 200)
                    }
                    data.append(item)
                    
        except Exception as e:
            self.logger.error(f"获取社交媒体数据失败: {str(e)}")
            
        return data
        
    def fetch_news_data(self):
        data = []
        
        try:
            news_sources = ['财经新闻', '证券时报', '上海证券报', '中国证券报']
            
            for source in news_sources:
                for i in range(3):
                    item = {
                        'id': f'news_{int(time.time())}_{i}',
                        'source': 'news',
                        'platform': source,
                        'title': f'{source}标题示例 {i}',
                        'content': f'{source}新闻内容示例，包含金融市场相关信息 {i}',
                        'author': f'author_{i}',
                        'timestamp': datetime.now().isoformat(),
                        'url': f'https://example.com/news/{i}'
                    }
                    data.append(item)
                    
        except Exception as e:
            self.logger.error(f"获取新闻数据失败: {str(e)}")
            
        return data
        
    def fetch_market_data(self):
        data = []
        
        try:
            stocks = ['000001', '000002', '600000', '600036', '601398', '000568', '600030', '600519', '000725', '002594']
            
            for stock in stocks:
                item = {
                    'id': f'market_{int(time.time())}_{stock}',
                    'source': 'market',
                    'stock_code': stock,
                    'stock_name': self.get_stock_name(stock),
                    'price': self.generate_realistic_price(stock),
                    'change': self.generate_realistic_change(),
                    'change_percent': self.generate_realistic_change_percent(),
                    'volume': self.generate_realistic_volume(),
                    'timestamp': datetime.now().isoformat()
                }
                data.append(item)
                    
        except Exception as e:
            self.logger.error(f"获取市场数据失败: {str(e)}")
            
        return data
    
    def get_stock_name(self, stock_code):
        stock_names = {
            '000001': '平安银行',
            '000002': '万科A',
            '600000': '浦发银行',
            '600036': '招商银行',
            '601398': '工商银行',
            '000568': '泸州老窖',
            '600030': '中信证券',
            '600519': '贵州茅台',
            '000725': '京东方A',
            '002594': '比亚迪'
        }
        return stock_names.get(stock_code, f'股票{stock_code}')
    
    def generate_realistic_price(self, stock_code):
        base_prices = {
            '000001': 10.5,
            '000002': 8.2,
            '600000': 7.8,
            '600036': 35.6,
            '601398': 4.5,
            '000568': 180.2,
            '600030': 22.5,
            '600519': 1680.0,
            '000725': 3.8,
            '002594': 220.5
        }
        base_price = base_prices.get(stock_code, 10.0)
        variation = (time.time() % 100) / 100.0 * base_price * 0.02
        return round(base_price + variation - base_price * 0.01, 2)
    
    def generate_realistic_change(self):
        return round((time.time() % 20 - 10) / 10.0, 2)
    
    def generate_realistic_change_percent(self):
        return round((time.time() % 20 - 10) / 100.0, 2)
    
    def generate_realistic_volume(self):
        base_volume = 10000000
        variation = int(time.time() % 10000000)
        return base_volume + variation
