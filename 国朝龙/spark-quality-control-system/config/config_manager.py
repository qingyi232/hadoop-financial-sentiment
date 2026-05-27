#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
import yaml

class ConfigManager:
    def __init__(self, config_path=None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(base_dir, 'config', 'config.yaml')
        
        self.config_path = config_path
        self.config = self.load_config()
        
    def load_config(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        else:
            return self.get_default_config()
            
    def get_default_config(self):
        return {
            'kafka': {
                'bootstrap_servers': 'localhost:9092',
                'topics': {
                    'social_media': 'social_media_data',
                    'news': 'news_data',
                    'market_data': 'market_data'
                }
            },
            'hdfs': {
                'namenode': 'localhost:9000',
                'base_path': '/financial_sentiment',
                'raw_data_path': '/financial_sentiment/raw',
                'processed_data_path': '/financial_sentiment/processed',
                'warehouse_path': '/financial_sentiment/warehouse'
            },
            'spark': {
                'app_name': 'FinancialSentimentAnalysis',
                'master': 'local[*]',
                'executor_memory': '4g',
                'driver_memory': '2g'
            },
            'hive': {
                'warehouse_dir': '/user/hive/warehouse',
                'database': 'financial_sentiment'
            },
            'sentiment': {
                'model_path': './models/sentiment_model.pkl',
                'threshold_positive': 0.6,
                'threshold_negative': 0.4
            },
            'risk': {
                'var_confidence': 0.95,
                'time_horizon': 1,
                'volatility_window': 30
            },
            'api': {
                'host': '0.0.0.0',
                'port': 8000,
                'debug': False
            },
            'visualization': {
                'host': '0.0.0.0',
                'port': 8080
            },
            'realtime': {
                'batch_interval': 60,
                'alert_threshold': 2.0
            },
            'logging': {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            }
        }
        
    def get(self, key, default=None):
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
        
    def save_config(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)
