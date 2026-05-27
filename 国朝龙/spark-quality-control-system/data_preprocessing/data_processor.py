#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import threading
import time
from datetime import datetime
from kafka import KafkaConsumer
import json

class DataProcessor:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        self.kafka_consumers = {}
        self.processors = {}
        
    def start(self):
        self.running = True
        self.logger.info("启动数据预处理模块...")
        
        self.setup_consumers()
        
        self.processors['social_media'] = threading.Thread(
            target=self.process_social_media,
            daemon=True
        )
        self.processors['news'] = threading.Thread(
            target=self.process_news,
            daemon=True
        )
        self.processors['market'] = threading.Thread(
            target=self.process_market,
            daemon=True
        )
        
        for processor in self.processors.values():
            processor.start()
            
        self.logger.info("数据预处理模块启动完成")
        
    def stop(self):
        self.running = False
        self.logger.info("停止数据预处理模块...")
        
        for consumer in self.kafka_consumers.values():
            consumer.close()
            
    def setup_consumers(self):
        bootstrap_servers = self.config.get('kafka.bootstrap_servers', 'localhost:9092')
        
        topics = {
            'social_media': self.config.get('kafka.topics.social_media', 'social_media_data'),
            'news': self.config.get('kafka.topics.news', 'news_data'),
            'market': self.config.get('kafka.topics.market_data', 'market_data')
        }
        
        for key, topic in topics.items():
            try:
                consumer = KafkaConsumer(
                    topic,
                    bootstrap_servers=bootstrap_servers,
                    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                    auto_offset_reset='latest',
                    enable_auto_commit=True,
                    group_id=f'processor_{key}'
                )
                self.kafka_consumers[key] = consumer
                self.logger.info(f"Kafka消费者连接成功: {topic}")
            except Exception as e:
                self.logger.error(f"Kafka消费者连接失败 {topic}: {str(e)}")
                
    def process_social_media(self):
        consumer = self.kafka_consumers.get('social_media')
        if not consumer:
            return
            
        while self.running:
            try:
                for message in consumer:
                    if not self.running:
                        break
                        
                    raw_data = message.value
                    processed_data = self.clean_social_media_data(raw_data)
                    
                    if processed_data:
                        self.assess_data_quality(processed_data, 'social_media')
                        self.save_to_hdfs(processed_data, 'social_media')
                    
            except Exception as e:
                self.logger.error(f"处理社交媒体数据错误: {str(e)}")
                time.sleep(5)
                
    def process_news(self):
        consumer = self.kafka_consumers.get('news')
        if not consumer:
            return
            
        while self.running:
            try:
                for message in consumer:
                    if not self.running:
                        break
                        
                    raw_data = message.value
                    processed_data = self.clean_news_data(raw_data)
                    self.save_to_hdfs(processed_data, 'news')
                    
            except Exception as e:
                self.logger.error(f"处理新闻数据错误: {str(e)}")
                time.sleep(5)
                
    def process_market(self):
        consumer = self.kafka_consumers.get('market')
        if not consumer:
            return
            
        while self.running:
            try:
                for message in consumer:
                    if not self.running:
                        break
                        
                    raw_data = message.value
                    processed_data = self.clean_market_data(raw_data)
                    self.save_to_hdfs(processed_data, 'market')
                    
            except Exception as e:
                self.logger.error(f"处理市场数据错误: {str(e)}")
                time.sleep(5)
                
    def clean_social_media_data(self, data):
        try:
            cleaned = {
                'id': data.get('id', ''),
                'source': data.get('source', 'social_media'),
                'platform': data.get('platform', ''),
                'content': self.clean_text(data.get('content', '')),
                'user_id': data.get('user_id', ''),
                'timestamp': self.normalize_timestamp(data.get('timestamp', '')),
                'likes': int(data.get('likes', 0)),
                'comments': int(data.get('comments', 0)),
                'shares': int(data.get('shares', 0)),
                'processed_at': datetime.now().isoformat()
            }
            return cleaned
        except Exception as e:
            self.logger.error(f"清洗社交媒体数据失败: {str(e)}")
            return None
            
    def clean_news_data(self, data):
        try:
            cleaned = {
                'id': data.get('id', ''),
                'source': data.get('source', 'news'),
                'platform': data.get('platform', ''),
                'title': self.clean_text(data.get('title', '')),
                'content': self.clean_text(data.get('content', '')),
                'author': data.get('author', ''),
                'timestamp': self.normalize_timestamp(data.get('timestamp', '')),
                'url': data.get('url', ''),
                'processed_at': datetime.now().isoformat()
            }
            return cleaned
        except Exception as e:
            self.logger.error(f"清洗新闻数据失败: {str(e)}")
            return None
            
    def clean_market_data(self, data):
        try:
            cleaned = {
                'id': data.get('id', ''),
                'source': data.get('source', 'market'),
                'stock_code': data.get('stock_code', ''),
                'stock_name': data.get('stock_name', ''),
                'price': float(data.get('price', 0.0)),
                'change': float(data.get('change', 0.0)),
                'change_percent': float(data.get('change_percent', 0.0)),
                'volume': int(data.get('volume', 0)),
                'timestamp': self.normalize_timestamp(data.get('timestamp', '')),
                'processed_at': datetime.now().isoformat()
            }
            return cleaned
        except Exception as e:
            self.logger.error(f"清洗市场数据失败: {str(e)}")
            return None
            
    def clean_text(self, text):
        if not text:
            return ''
            
        import re
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
        
    def normalize_timestamp(self, timestamp):
        if not timestamp:
            return datetime.now().isoformat()
            
        try:
            from dateutil import parser
            dt = parser.parse(timestamp)
            return dt.isoformat()
        except:
            return timestamp
            
    def save_to_hdfs(self, data, data_type):
        try:
            import os
            
            hdfs_path = self.config.get('hdfs.processed_data_path', '/financial_sentiment/processed')
            local_path = os.path.join('data', data_type)
            os.makedirs(local_path, exist_ok=True)
            
            filename = f"{data_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(local_path, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
            self.logger.info(f"数据已保存到本地: {filepath}")
            
        except Exception as e:
            self.logger.error(f"保存数据到HDFS失败: {str(e)}")
    
    def assess_data_quality(self, data, data_type):
        try:
            if not data:
                return {
                    'data_type': data_type,
                    'total_records': 0,
                    'quality_score': 0,
                    'issues': ['数据为空']
                }
            
            quality_report = {
                'data_type': data_type,
                'total_records': 1,
                'duplicate_count': 0,
                'missing_values': {},
                'invalid_values': {},
                'data_types': {},
                'quality_score': 100,
                'issues': []
            }
            
            if isinstance(data, list):
                quality_report['total_records'] = len(data)
                
                for item in data:
                    self.check_data_item_quality(item, quality_report)
            else:
                self.check_data_item_quality(data, quality_report)
            
            quality_report['quality_score'] = self.calculate_quality_score(quality_report)
            
            self.save_quality_report(quality_report)
            
            return quality_report
            
        except Exception as e:
            self.logger.error(f"评估数据质量失败: {str(e)}")
            return {
                'data_type': data_type,
                'quality_score': 0,
                'issues': [str(e)]
            }
    
    def check_data_item_quality(self, item, quality_report):
        if not isinstance(item, dict):
            quality_report['issues'].append(f"数据项不是字典类型: {type(item)}")
            return
        
        for key, value in item.items():
            if value is None or value == '':
                if key not in quality_report['missing_values']:
                    quality_report['missing_values'][key] = 0
                quality_report['missing_values'][key] += 1
                quality_report['issues'].append(f"字段 {key} 缺失值")
            
            if key not in quality_report['data_types']:
                quality_report['data_types'][key] = type(value).__name__
            
            if key == 'price' or key == 'volume':
                try:
                    float(value)
                except (ValueError, TypeError):
                    if key not in quality_report['invalid_values']:
                        quality_report['invalid_values'][key] = 0
                    quality_report['invalid_values'][key] += 1
                    quality_report['issues'].append(f"字段 {key} 包含无效数值")
    
    def calculate_quality_score(self, quality_report):
        total_fields = len(quality_report['missing_values']) + len(quality_report['invalid_values'])
        if total_fields == 0:
            return 100
        
        total_issues = sum(quality_report['missing_values'].values()) + sum(quality_report['invalid_values'].values())
        total_records = quality_report['total_records'] * total_fields
        
        if total_records == 0:
            return 100
        
        quality_score = max(0, 100 - (total_issues / total_records * 100))
        return round(quality_score, 2)
    
    def save_quality_report(self, quality_report):
        try:
            import os
            report_dir = os.path.join('data', 'quality_reports')
            os.makedirs(report_dir, exist_ok=True)
            
            filename = f"quality_report_{quality_report['data_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(report_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(quality_report, f, ensure_ascii=False, indent=2)
                
            self.logger.info(f"数据质量报告已保存: {filepath}")
            
        except Exception as e:
            self.logger.error(f"保存数据质量报告失败: {str(e)}")
