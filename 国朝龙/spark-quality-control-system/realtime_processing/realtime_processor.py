#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import threading
import time
import json
import os
from datetime import datetime, timedelta
from collections import defaultdict
import numpy as np

class RealtimeProcessor:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        self.batch_interval = self.config.get('realtime.batch_interval', 60)
        self.alert_threshold = self.config.get('realtime.alert_threshold', 2.0)
        
        self.price_history = defaultdict(list)
        self.sentiment_history = defaultdict(list)
        self.alerts = []
        
    def start(self):
        self.running = True
        self.logger.info("启动实时处理与预警模块...")
        
        self.processor_thread = threading.Thread(
            target=self.run_processing,
            daemon=True
        )
        self.processor_thread.start()
        
        self.alert_thread = threading.Thread(
            target=self.run_alert_monitoring,
            daemon=True
        )
        self.alert_thread.start()
        
        self.logger.info("实时处理与预警模块启动完成")
        
    def stop(self):
        self.running = False
        self.logger.info("停止实时处理与预警模块...")
        
    def run_processing(self):
        while self.running:
            try:
                self.process_realtime_data()
                self.update_indicators()
                
            except Exception as e:
                self.logger.error(f"实时处理错误: {str(e)}")
                
            time.sleep(self.batch_interval)
            
    def run_alert_monitoring(self):
        while self.running:
            try:
                self.check_price_anomalies()
                self.check_sentiment_anomalies()
                self.check_volume_anomalies()
                self.generate_alerts()
                
            except Exception as e:
                self.logger.error(f"预警监控错误: {str(e)}")
                
            time.sleep(30)
            
    def process_realtime_data(self):
        try:
            data_dir = os.path.join('data', 'market')
            if not os.path.exists(data_dir):
                return
                
            files = [f for f in os.listdir(data_dir) if f.endswith('.json')]
            
            for filename in files[-5:]:
                filepath = os.path.join(data_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                stock_code = data.get('stock_code', '')
                price = data.get('price', 0.0)
                change_percent = data.get('change_percent', 0.0)
                volume = data.get('volume', 0)
                timestamp = data.get('timestamp', '')
                
                self.price_history[stock_code].append({
                    'price': price,
                    'change_percent': change_percent,
                    'volume': volume,
                    'timestamp': timestamp
                })
                
                if len(self.price_history[stock_code]) > 100:
                    self.price_history[stock_code] = self.price_history[stock_code][-100:]
                    
        except Exception as e:
            self.logger.error(f"处理实时数据失败: {str(e)}")
            
    def update_indicators(self):
        try:
            for stock_code, history in self.price_history.items():
                if len(history) < 10:
                    continue
                    
                prices = [h['price'] for h in history]
                change_percents = [h['change_percent'] for h in history]
                volumes = [h['volume'] for h in history]
                
                ma_5 = np.mean(prices[-5:])
                ma_10 = np.mean(prices[-10:])
                ma_20 = np.mean(prices[-20:]) if len(prices) >= 20 else ma_10
                
                volatility = np.std(change_percents[-10:]) if len(change_percents) >= 10 else 0.0
                
                avg_volume = np.mean(volumes[-10:]) if len(volumes) >= 10 else volumes[-1]
                
                latest = history[-1]
                
                latest['ma_5'] = ma_5
                latest['ma_10'] = ma_10
                latest['ma_20'] = ma_20
                latest['volatility'] = volatility
                latest['avg_volume'] = avg_volume
                
                self.price_history[stock_code][-1] = latest
                
        except Exception as e:
            self.logger.error(f"更新指标失败: {str(e)}")
            
    def check_price_anomalies(self):
        try:
            for stock_code, history in self.price_history.items():
                if len(history) < 20:
                    continue
                    
                latest = history[-1]
                price = latest['price']
                change_percent = latest['change_percent']
                volatility = latest.get('volatility', 0.0)
                
                if abs(change_percent) > self.alert_threshold:
                    severity = 'high' if abs(change_percent) > self.alert_threshold * 2 else 'medium'
                    alert = {
                        'type': 'price_anomaly',
                        'stock_code': stock_code,
                        'severity': severity,
                        'message': f'{stock_code} 价格异常波动: {change_percent:.2f}%',
                        'price': price,
                        'change_percent': change_percent,
                        'timestamp': latest['timestamp']
                    }
                    self.alerts.append(alert)
                
                if volatility > 0.05:
                    severity = 'high' if volatility > 0.1 else 'medium'
                    alert = {
                        'type': 'volatility_anomaly',
                        'stock_code': stock_code,
                        'severity': severity,
                        'message': f'{stock_code} 波动率过高: {volatility:.2%}',
                        'volatility': volatility,
                        'timestamp': latest['timestamp']
                    }
                    self.alerts.append(alert)
                
                if len(history) >= 30:
                    prices = [h['price'] for h in history[-30:]]
                    mean_price = np.mean(prices)
                    std_price = np.std(prices)
                    
                    if std_price > 0:
                        z_score = abs(price - mean_price) / std_price
                        
                        if z_score > 3:
                            alert = {
                                'type': 'statistical_anomaly',
                                'stock_code': stock_code,
                                'severity': 'high',
                                'message': f'{stock_code} 价格统计异常 (Z-score: {z_score:.2f})',
                                'price': price,
                                'mean_price': mean_price,
                                'z_score': z_score,
                                'timestamp': latest['timestamp']
                            }
                            self.alerts.append(alert)
                    
                    if len(history) >= 10:
                        recent_prices = [h['price'] for h in history[-10:]]
                        trend = np.polyfit(range(len(recent_prices)), recent_prices, 1)[0]
                        
                        if abs(trend) > mean_price * 0.02:
                            direction = '上涨' if trend > 0 else '下跌'
                            alert = {
                                'type': 'trend_anomaly',
                                'stock_code': stock_code,
                                'severity': 'medium',
                                'message': f'{stock_code} 价格趋势异常: {direction}过快',
                                'trend': trend,
                                'timestamp': latest['timestamp']
                            }
                            self.alerts.append(alert)
                    
        except Exception as e:
            self.logger.error(f"检查价格异常失败: {str(e)}")
            
    def check_sentiment_anomalies(self):
        try:
            sentiment_dir = os.path.join('data', 'sentiment_analysis')
            if not os.path.exists(sentiment_dir):
                return
                
            files = [f for f in os.listdir(sentiment_dir) if f.endswith('.json')]
            
            sentiment_scores = []
            for filename in files[-5:]:
                filepath = os.path.join(sentiment_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    results = json.load(f)
                    
                for result in results:
                    sentiment_scores.append(result.get('score', 0.5))
                    
            if len(sentiment_scores) >= 10:
                recent_scores = sentiment_scores[-10:]
                avg_score = np.mean(recent_scores)
                
                if avg_score < 0.3:
                    alert = {
                        'type': 'sentiment_anomaly',
                        'severity': 'high',
                        'message': f'市场情绪过度悲观: {avg_score:.2f}',
                        'avg_sentiment_score': avg_score,
                        'timestamp': datetime.now().isoformat()
                    }
                    self.alerts.append(alert)
                elif avg_score > 0.7:
                    alert = {
                        'type': 'sentiment_anomaly',
                        'severity': 'medium',
                        'message': f'市场情绪过度乐观: {avg_score:.2f}',
                        'avg_sentiment_score': avg_score,
                        'timestamp': datetime.now().isoformat()
                    }
                    self.alerts.append(alert)
                    
        except Exception as e:
            self.logger.error(f"检查情绪异常失败: {str(e)}")
            
    def check_volume_anomalies(self):
        try:
            for stock_code, history in self.price_history.items():
                if len(history) < 10:
                    continue
                    
                latest = history[-1]
                volume = latest['volume']
                avg_volume = latest.get('avg_volume', volume)
                
                if avg_volume > 0:
                    volume_ratio = volume / avg_volume
                    
                    if volume_ratio > 3.0:
                        alert = {
                            'type': 'volume_anomaly',
                            'stock_code': stock_code,
                            'severity': 'high',
                            'message': f'{stock_code} 成交量异常放大: {volume_ratio:.2f}倍',
                            'volume': volume,
                            'avg_volume': avg_volume,
                            'volume_ratio': volume_ratio,
                            'timestamp': latest['timestamp']
                        }
                        self.alerts.append(alert)
                    elif volume_ratio > 2.0:
                        alert = {
                            'type': 'volume_anomaly',
                            'stock_code': stock_code,
                            'severity': 'medium',
                            'message': f'{stock_code} 成交量显著增加: {volume_ratio:.2f}倍',
                            'volume': volume,
                            'avg_volume': avg_volume,
                            'volume_ratio': volume_ratio,
                            'timestamp': latest['timestamp']
                        }
                        self.alerts.append(alert)
                        
        except Exception as e:
            self.logger.error(f"检查成交量异常失败: {str(e)}")
            
    def generate_alerts(self):
        if not self.alerts:
            return
            
        try:
            alert_dir = os.path.join('data', 'alerts')
            os.makedirs(alert_dir, exist_ok=True)
            
            alert_filename = f"alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            alert_filepath = os.path.join(alert_dir, alert_filename)
            
            with open(alert_filepath, 'w', encoding='utf-8') as f:
                json.dump(self.alerts, f, ensure_ascii=False, indent=2)
                
            high_alerts = [a for a in self.alerts if a['severity'] == 'high']
            if high_alerts:
                self.logger.warning(f"发现 {len(high_alerts)} 个高风险预警")
                
            self.alerts = []
            
        except Exception as e:
            self.logger.error(f"生成预警失败: {str(e)}")
            
    def get_realtime_data(self, stock_code=None):
        if stock_code:
            return self.price_history.get(stock_code, [])
        else:
            return dict(self.price_history)
            
    def get_latest_alerts(self, limit=10):
        try:
            alert_dir = os.path.join('data', 'alerts')
            if not os.path.exists(alert_dir):
                return []
                
            files = sorted([f for f in os.listdir(alert_dir) if f.endswith('.json')], reverse=True)[:limit]
            
            all_alerts = []
            for filename in files:
                filepath = os.path.join(alert_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    alerts = json.load(f)
                    all_alerts.extend(alerts)
                    
            return all_alerts[:limit]
            
        except Exception as e:
            self.logger.error(f"获取预警失败: {str(e)}")
            return []
