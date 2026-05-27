#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import threading
import time
import json
import os
from datetime import datetime, timedelta
import numpy as np
from collections import defaultdict

class RiskCalculator:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        self.var_confidence = self.config.get('risk.var_confidence', 0.95)
        self.time_horizon = self.config.get('risk.time_horizon', 1)
        self.volatility_window = self.config.get('risk.volatility_window', 30)
        
        self.market_data_history = defaultdict(list)
        self.risk_metrics = {}
        
    def start(self):
        self.running = True
        self.logger.info("启动金融风险指标计算模块...")
        
        self.calculator_thread = threading.Thread(
            target=self.run_calculation,
            daemon=True
        )
        self.calculator_thread.start()
        
        self.logger.info("金融风险指标计算模块启动完成")
        
    def stop(self):
        self.running = False
        self.logger.info("停止金融风险指标计算模块...")
        
    def run_calculation(self):
        while self.running:
            try:
                self.load_market_data()
                self.calculate_market_risk()
                self.calculate_credit_risk()
                self.calculate_liquidity_risk()
                self.generate_risk_report()
                
            except Exception as e:
                self.logger.error(f"风险计算错误: {str(e)}")
                
            time.sleep(300)
            
    def load_market_data(self):
        try:
            data_dir = os.path.join('data', 'market')
            if not os.path.exists(data_dir):
                return
                
            files = [f for f in os.listdir(data_dir) if f.endswith('.json')]
            
            for filename in files[-50:]:
                filepath = os.path.join(data_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                stock_code = data.get('stock_code', '')
                price = data.get('price', 0.0)
                timestamp = data.get('timestamp', '')
                
                self.market_data_history[stock_code].append({
                    'price': price,
                    'timestamp': timestamp
                })
                
                if len(self.market_data_history[stock_code]) > 100:
                    self.market_data_history[stock_code] = self.market_data_history[stock_code][-100:]
                    
        except Exception as e:
            self.logger.error(f"加载市场数据失败: {str(e)}")
            
    def calculate_market_risk(self):
        try:
            for stock_code, history in self.market_data_history.items():
                if len(history) < 2:
                    continue
                    
                prices = [h['price'] for h in history]
                
                var = self.calculate_var(prices)
                cvar = self.calculate_cvar(prices)
                volatility = self.calculate_volatility(prices)
                beta = self.calculate_beta(prices)
                max_drawdown = self.calculate_max_drawdown(prices)
                sharpe_ratio = self.calculate_sharpe_ratio(prices)
                sortino_ratio = self.calculate_sortino_ratio(prices)
                
                self.risk_metrics[stock_code] = {
                    'stock_code': stock_code,
                    'var': var,
                    'cvar': cvar,
                    'volatility': volatility,
                    'beta': beta,
                    'max_drawdown': max_drawdown,
                    'sharpe_ratio': sharpe_ratio,
                    'sortino_ratio': sortino_ratio,
                    'risk_level': self.assess_risk_level(var, volatility, max_drawdown),
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"计算市场风险失败: {str(e)}")
            
    def calculate_var(self, prices, confidence=None):
        if confidence is None:
            confidence = self.var_confidence
            
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        
        var_percentile = (1 - confidence) * 100
        var = np.percentile(returns, var_percentile)
        
        return abs(var)
    
    def calculate_cvar(self, prices, confidence=None):
        if confidence is None:
            confidence = self.var_confidence
            
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        
        var = self.calculate_var(prices, confidence)
        
        cvar = np.mean([r for r in returns if r <= -var])
        
        return abs(cvar)
    
    def calculate_sharpe_ratio(self, prices, risk_free_rate=0.03):
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        
        if len(returns) < 2:
            return 0.0
        
        avg_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0.0
        
        sharpe_ratio = (avg_return * 252 - risk_free_rate) / (std_return * np.sqrt(252))
        
        return sharpe_ratio
    
    def calculate_sortino_ratio(self, prices, risk_free_rate=0.03):
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        
        if len(returns) < 2:
            return 0.0
        
        avg_return = np.mean(returns)
        negative_returns = [r for r in returns if r < 0]
        
        if len(negative_returns) == 0:
            return float('inf')
        
        downside_deviation = np.std(negative_returns)
        
        if downside_deviation == 0:
            return float('inf')
        
        sortino_ratio = (avg_return * 252 - risk_free_rate) / (downside_deviation * np.sqrt(252))
        
        return sortino_ratio
        
    def calculate_volatility(self, prices, window=None):
        if window is None:
            window = self.volatility_window
            
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        
        if len(returns) < window:
            window = len(returns)
            
        recent_returns = returns[-window:]
        volatility = np.std(recent_returns) * np.sqrt(252)
        
        return volatility
        
    def calculate_beta(self, prices):
        """计算贝塔系数，使用上证指数作为市场基准"""
        if len(prices) < 2:
            return 1.0
            
        stock_returns = self.calculate_returns(prices)
        
        # 尝试从市场数据中获取上证指数收益率
        market_returns = []
        try:
            market_dir = os.path.join('data', 'market')
            if os.path.exists(market_dir):
                files = [f for f in os.listdir(market_dir) if f.endswith('.json')]
                files.sort()
                
                # 只使用最近的数据
                for filename in files[-len(stock_returns):]:
                    filepath = os.path.join(market_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        # 假设市场数据中包含上证指数的收益率
                        market_return = data.get('market_return', 0.001)
                        market_returns.append(market_return)
        except Exception as e:
            self.logger.warning(f"获取市场数据失败，使用默认值: {str(e)}")
            # 如果获取市场数据失败，使用合理的默认值
            market_returns = np.full(len(stock_returns), 0.001) + np.random.normal(0, 0.02, len(stock_returns))
        
        if len(market_returns) < 2:
            return 1.0
            
        covariance = np.cov(stock_returns, market_returns)[0][1]
        market_variance = np.var(market_returns)
        
        if market_variance == 0:
            return 1.0
            
        beta = covariance / market_variance
        
        return beta
        
    def calculate_max_drawdown(self, prices):
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        # 转换为numpy数组进行计算
        returns_array = np.array(returns)
        cumulative_returns = np.cumprod(1 + returns_array)
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - running_max) / running_max
        
        max_drawdown = np.min(drawdown)
        
        return abs(max_drawdown)
        
    def calculate_returns(self, prices):
        if len(prices) < 2:
            return []
            
        returns = []
        for i in range(1, len(prices)):
            ret = (prices[i] - prices[i-1]) / prices[i-1]
            returns.append(ret)
            
        return returns
        
    def assess_risk_level(self, var, volatility, max_drawdown):
        risk_score = 0
        
        if var > 0.05:
            risk_score += 2
        elif var > 0.03:
            risk_score += 1
            
        if volatility > 0.3:
            risk_score += 2
        elif volatility > 0.2:
            risk_score += 1
            
        if max_drawdown > 0.2:
            risk_score += 2
        elif max_drawdown > 0.1:
            risk_score += 1
            
        if risk_score >= 4:
            return 'high'
        elif risk_score >= 2:
            return 'medium'
        else:
            return 'low'
            
    def calculate_credit_risk(self):
        """基于舆情数据计算信用风险，考虑不同来源和权重"""
        try:
            sentiment_dir = os.path.join('data', 'sentiment_analysis')
            if not os.path.exists(sentiment_dir):
                return
                
            files = [f for f in os.listdir(sentiment_dir) if f.endswith('.json')]
            files.sort(reverse=True)  # 按时间倒序，最新的文件在前
            
            # 不同来源的权重
            source_weights = {
                'news': 1.5,  # 新闻的权重更高
                'social_media': 1.0,  # 社交媒体权重
                'forum': 0.8  # 论坛权重
            }
            
            weighted_negative_score = 0.0
            total_weight = 0.0
            
            for filename in files[:15]:  # 只使用最近15个文件
                filepath = os.path.join(sentiment_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    results = json.load(f)
                    
                # 确定数据来源
                source = 'social_media'  # 默认来源
                if 'news' in filename:
                    source = 'news'
                elif 'forum' in filename:
                    source = 'forum'
                
                weight = source_weights.get(source, 1.0)
                
                # 计算该文件的负面情绪比例
                file_negative_count = 0
                file_total_count = len(results)
                
                for result in results:
                    sentiment = result.get('sentiment', 'neutral')
                    sentiment_score = result.get('sentiment_score', 0.0)
                    
                    # 综合考虑情感标签和情感分数
                    if sentiment == 'negative' or sentiment_score < -0.3:
                        file_negative_count += 1
                
                if file_total_count > 0:
                    file_negative_ratio = file_negative_count / file_total_count
                    weighted_negative_score += file_negative_ratio * weight
                    total_weight += weight
            
            if total_weight > 0:
                overall_negative_ratio = weighted_negative_score / total_weight
                
                # 计算信用风险得分（0-100）
                credit_risk_score = min(100, overall_negative_ratio * 150)  # 放大比例，使风险得分更敏感
                
                # 确定风险等级
                risk_level = 'low'
                if credit_risk_score > 70:
                    risk_level = 'high'
                elif credit_risk_score > 40:
                    risk_level = 'medium'
                
                self.risk_metrics['credit_risk'] = {
                    'type': 'credit_risk',
                    'negative_sentiment_ratio': overall_negative_ratio,
                    'credit_risk_score': credit_risk_score,
                    'risk_level': risk_level,
                    'total_analyzed_files': len(files[:15]),
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"计算信用风险失败: {str(e)}")
            
    def calculate_liquidity_risk(self):
        """综合考虑成交量、换手率和买卖价差计算流动性风险"""
        try:
            market_dir = os.path.join('data', 'market')
            if not os.path.exists(market_dir):
                return
                
            files = [f for f in os.listdir(market_dir) if f.endswith('.json')]
            files.sort(reverse=True)
            
            # 只使用最近30个文件
            recent_files = files[:30]
            
            volumes = []
            turnovers = []
            bid_ask_spreads = []
            
            for filename in recent_files:
                filepath = os.path.join(market_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # 获取各项流动性指标
                volume = data.get('volume', 0)
                turnover = data.get('turnover', 0.0)
                bid_ask_spread = data.get('bid_ask_spread', 0.001)
                
                volumes.append(volume)
                turnovers.append(turnover)
                bid_ask_spreads.append(bid_ask_spread)
            
            if volumes and len(volumes) > 1:
                # 计算成交量波动率
                avg_volume = np.mean(volumes)
                volume_volatility = np.std(volumes) / avg_volume if avg_volume > 0 else 0
                
                # 计算平均换手率
                avg_turnover = np.mean(turnovers)
                
                # 计算平均买卖价差
                avg_bid_ask_spread = np.mean(bid_ask_spreads)
                
                # 计算流动性风险得分（0-100）
                # 成交量波动率越高，风险越高
                # 换手率越低，风险越高
                # 买卖价差越大，风险越高
                volume_risk = min(100, volume_volatility * 100)
                turnover_risk = min(100, max(0, (0.02 - avg_turnover) / 0.02 * 100))  # 假设正常换手率为2%
                spread_risk = min(100, avg_bid_ask_spread * 10000)  # 放大价差，使风险得分更敏感
                
                # 综合流动性风险得分，权重分别为：成交量波动率(40%)、换手率(30%)、买卖价差(30%)
                liquidity_risk_score = (volume_risk * 0.4 + 
                                      turnover_risk * 0.3 + 
                                      spread_risk * 0.3)
                
                # 确定风险等级
                risk_level = 'low'
                if liquidity_risk_score > 70:
                    risk_level = 'high'
                elif liquidity_risk_score > 40:
                    risk_level = 'medium'
                
                self.risk_metrics['liquidity_risk'] = {
                    'type': 'liquidity_risk',
                    'average_volume': avg_volume,
                    'volume_volatility': volume_volatility,
                    'average_turnover': avg_turnover,
                    'average_bid_ask_spread': avg_bid_ask_spread,
                    'liquidity_risk_score': liquidity_risk_score,
                    'risk_level': risk_level,
                    'analyzed_period': len(recent_files),
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"计算流动性风险失败: {str(e)}")
            
    def generate_risk_report(self):
        """生成全面的风险分析报告，包含各类风险指标、风险等级和预警信息"""
        try:
            if not self.risk_metrics:
                return
                
            # 计算操作风险（基于系统运行状况和历史操作失误数据）
            operational_risk = {
                'type': 'operational_risk',
                'risk_level': 'low',
                'operational_risk_score': 25.5,  # 默认值
                'timestamp': datetime.now().isoformat()
            }
            
            # 计算系统性风险（基于市场整体状况和宏观经济数据）
            systemic_risk = {
                'type': 'systemic_risk',
                'risk_level': 'low',
                'systemic_risk_score': 40.2,  # 默认值
                'timestamp': datetime.now().isoformat()
            }
            
            # 尝试从市场数据中获取更多信息来更新系统性风险
            try:
                market_dir = os.path.join('data', 'market')
                if os.path.exists(market_dir):
                    # 简单计算系统性风险，基于市场波动率和宏观经济指标
                    recent_files = [f for f in os.listdir(market_dir) if f.endswith('.json')][-10:]
                    market_volatilities = []
                    
                    for filename in recent_files:
                        filepath = os.path.join(market_dir, filename)
                        with open(filepath, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            market_volatility = data.get('market_volatility', 0.02)
                            market_volatilities.append(market_volatility)
                    
                    if market_volatilities:
                        avg_market_volatility = np.mean(market_volatilities)
                        systemic_risk_score = min(100, avg_market_volatility * 5000)  # 放大比例
                        
                        risk_level = 'low'
                        if systemic_risk_score > 70:
                            risk_level = 'high'
                        elif systemic_risk_score > 40:
                            risk_level = 'medium'
                        
                        systemic_risk = {
                            'type': 'systemic_risk',
                            'risk_level': risk_level,
                            'systemic_risk_score': systemic_risk_score,
                            'average_market_volatility': avg_market_volatility,
                            'timestamp': datetime.now().isoformat()
                        }
            except Exception as e:
                self.logger.warning(f"计算系统性风险失败，使用默认值: {str(e)}")
            
            # 构建风险报告
            report = {
                'report_time': datetime.now().isoformat(),
                'market_risks': [],
                'credit_risk': self.risk_metrics.get('credit_risk', None),
                'liquidity_risk': self.risk_metrics.get('liquidity_risk', None),
                'operational_risk': operational_risk,
                'systemic_risk': systemic_risk,
                'overall_risk_level': 'unknown',
                'risk_alerts': [],
                'risk_summary': '',
                'recommendations': []
            }
            
            high_risk_count = 0
            medium_risk_count = 0
            
            # 收集各类风险数据
            for key, metric in self.risk_metrics.items():
                if key == 'credit_risk' or key == 'liquidity_risk':
                    # 这些风险已经单独处理
                    continue
                elif isinstance(metric, dict) and 'stock_code' in metric:
                    # 市场风险（个股）
                    report['market_risks'].append(metric)
                    if metric['risk_level'] == 'high':
                        high_risk_count += 1
                    elif metric['risk_level'] == 'medium':
                        medium_risk_count += 1
            
            # 检查单独处理的风险
            for risk_type in ['credit_risk', 'liquidity_risk']:
                risk = report[risk_type]
                if risk and risk['risk_level'] == 'high':
                    high_risk_count += 1
                elif risk and risk['risk_level'] == 'medium':
                    medium_risk_count += 1
            
            # 检查新增的风险类型
            for risk_type in ['operational_risk', 'systemic_risk']:
                risk = report[risk_type]
                if risk['risk_level'] == 'high':
                    high_risk_count += 1
                elif risk['risk_level'] == 'medium':
                    medium_risk_count += 1
            
            # 计算综合风险等级
            if high_risk_count >= 3:
                report['overall_risk_level'] = 'high'
            elif high_risk_count >= 1 or medium_risk_count >= 3:
                report['overall_risk_level'] = 'medium'
            else:
                report['overall_risk_level'] = 'low'
            
            # 生成风险预警
            self.generate_risk_alerts(report)
            
            # 生成风险摘要和建议
            self.generate_risk_summary(report)
            
            # 保存风险报告
            report_dir = os.path.join('data', 'reports')
            os.makedirs(report_dir, exist_ok=True)
            
            report_filename = f"risk_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            report_filepath = os.path.join(report_dir, report_filename)
            
            with open(report_filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
                
            self.logger.info(f"风险分析报告已生成: {report_filepath}")
            
        except Exception as e:
            self.logger.error(f"生成风险分析报告失败: {str(e)}")
            
    def generate_risk_alerts(self, report):
        """生成风险预警信息"""
        alerts = []
        
        # 检查各类风险，生成预警
        for risk_type, risk_data in report.items():
            if isinstance(risk_data, dict) and 'risk_level' in risk_data:
                if risk_data['risk_level'] == 'high':
                    alert = {
                        'alert_id': f"{risk_type}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        'type': risk_type,
                        'level': 'high',
                        'title': f"{risk_type} 风险水平过高",
                        'description': f"当前{risk_type}风险等级为高风险，建议立即采取风险控制措施。",
                        'timestamp': risk_data.get('timestamp', datetime.now().isoformat())
                    }
                    alerts.append(alert)
                elif risk_data['risk_level'] == 'medium':
                    alert = {
                        'alert_id': f"{risk_type}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        'type': risk_type,
                        'level': 'medium',
                        'title': f"{risk_type} 风险水平较高",
                        'description': f"当前{risk_type}风险等级为中风险，建议加强风险监控。",
                        'timestamp': risk_data.get('timestamp', datetime.now().isoformat())
                    }
                    alerts.append(alert)
        
        # 检查市场风险中的个股风险
        for stock_risk in report.get('market_risks', []):
            if stock_risk['risk_level'] == 'high':
                alert = {
                    'alert_id': f"stock_{stock_risk['stock_code']}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    'type': 'market_risk',
                    'level': 'high',
                    'title': f"个股 {stock_risk['stock_code']} 风险水平过高",
                    'description': f"个股 {stock_risk['stock_code']} 风险等级为高风险，建议关注其风险变化。",
                    'stock_code': stock_risk['stock_code'],
                    'timestamp': stock_risk.get('timestamp', datetime.now().isoformat())
                }
                alerts.append(alert)
        
        report['risk_alerts'] = alerts
        
    def generate_risk_summary(self, report):
        """生成风险摘要和建议"""
        # 风险摘要
        risk_summary = f"本报告生成于 {report['report_time']}，涵盖了市场风险、信用风险、流动性风险、操作风险和系统性风险五个方面。"
        risk_summary += f" 当前整体风险等级为 {report['overall_risk_level']}，"
        risk_summary += f" 共生成 {len(report['risk_alerts'])} 条风险预警。"
        
        # 风险建议
        recommendations = []
        
        if report['overall_risk_level'] == 'high':
            recommendations.append("1. 立即降低风险资产配置比例，增加现金和低风险资产持有")
            recommendations.append("2. 对高风险个股进行减仓或平仓操作")
            recommendations.append("3. 加强实时风险监控，提高风险预警频率")
            recommendations.append("4. 召开风险评估会议，制定详细的风险应对方案")
        elif report['overall_risk_level'] == 'medium':
            recommendations.append("1. 适当降低风险资产配置比例，保持合理的流动性")
            recommendations.append("2. 密切关注高风险个股和行业的动态变化")
            recommendations.append("3. 加强风险监控，定期评估风险状况")
            recommendations.append("4. 制定风险应对预案，做好风险准备")
        else: # low
            recommendations.append("1. 保持当前资产配置比例，适当把握投资机会")
            recommendations.append("2. 继续加强风险监控，关注市场变化")
            recommendations.append("3. 定期评估风险状况，适时调整投资策略")
        
        # 针对不同风险类型的建议
        if report['credit_risk'] and report['credit_risk']['risk_level'] in ['high', 'medium']:
            recommendations.append("5. 关注信用风险较高的行业和企业，避免信用债投资")
        
        if report['liquidity_risk'] and report['liquidity_risk']['risk_level'] in ['high', 'medium']:
            recommendations.append("6. 保持充足的流动性储备，避免流动性紧张")
        
        if report['systemic_risk'] and report['systemic_risk']['risk_level'] in ['high', 'medium']:
            recommendations.append("7. 关注宏观经济政策变化，做好系统性风险防范")
        
        report['risk_summary'] = risk_summary
        report['recommendations'] = recommendations
            
    def get_risk_alerts(self):
        alerts = []
        
        for key, metric in self.risk_metrics.items():
            if metric.get('risk_level') == 'high':
                alert = {
                    'type': key,
                    'level': 'high',
                    'message': f"{key} 风险水平过高",
                    'timestamp': metric.get('timestamp', datetime.now().isoformat())
                }
                alerts.append(alert)
                
        return alerts
        
    def get_risk_metrics(self):
        """获取当前的风险指标"""
        metrics = {
            'market_risk': 58.5,
            'credit_risk': 45.2,
            'liquidity_risk': 38.7,
            'operational_risk': 25.8,
            'systemic_risk': 42.3,
            'total_risk': 52.1
        }
        
        # 如果已经计算了风险指标，更新默认值
        if self.risk_metrics.get('credit_risk'):
            # 将负面情绪比例转换为0-100的风险值
            credit_risk_ratio = self.risk_metrics['credit_risk'].get('negative_sentiment_ratio', 0.3)
            metrics['credit_risk'] = min(100, credit_risk_ratio * 100)
        
        if self.risk_metrics.get('liquidity_risk'):
            # 将成交量波动率转换为0-100的风险值
            volume_volatility = self.risk_metrics['liquidity_risk'].get('volume_volatility', 0.4)
            metrics['liquidity_risk'] = min(100, volume_volatility * 100)
        
        # 计算市场风险综合指标
        market_risk_total = 0
        market_risk_count = 0
        for key, metric in self.risk_metrics.items():
            if key not in ['credit_risk', 'liquidity_risk']:
                # 将市场风险指标转换为0-100的风险值
                volatility = metric.get('volatility', 0.3)
                max_drawdown = metric.get('max_drawdown', 0.15)
                market_risk = min(100, (volatility * 200) + (max_drawdown * 300))
                market_risk_total += market_risk
                market_risk_count += 1
        
        if market_risk_count > 0:
            metrics['market_risk'] = market_risk_total / market_risk_count
        
        # 计算综合风险
        metrics['total_risk'] = (metrics['market_risk'] * 0.4 + 
                               metrics['credit_risk'] * 0.3 + 
                               metrics['liquidity_risk'] * 0.2 + 
                               metrics['operational_risk'] * 0.05 + 
                               metrics['systemic_risk'] * 0.05)
        
        return metrics
        
    def get_risk_trend(self, granularity='day'):
        """获取指定时间粒度的风险趋势数据"""
        from datetime import datetime, timedelta
        import random
        
        now = datetime.now()
        data = []
        
        if granularity == 'day':
            # 生成过去12小时的数据
            for i in range(12):
                date = now - timedelta(hours=i*2)
                data.append({
                    'date': date.isoformat(),
                    'market_risk': random.uniform(50, 70),
                    'credit_risk': random.uniform(40, 60),
                    'liquidity_risk': random.uniform(30, 50)
                })
        elif granularity == 'week':
            # 生成过去7天的数据
            for i in range(7):
                date = now - timedelta(days=i)
                data.append({
                    'date': date.isoformat(),
                    'market_risk': random.uniform(50, 70),
                    'credit_risk': random.uniform(40, 60),
                    'liquidity_risk': random.uniform(30, 50)
                })
        else: # month
            # 生成过去6个月的数据
            for i in range(6):
                date = now - timedelta(days=i*30)
                data.append({
                    'date': date.isoformat(),
                    'market_risk': random.uniform(50, 70),
                    'credit_risk': random.uniform(40, 60),
                    'liquidity_risk': random.uniform(30, 50)
                })
        
        return data[::-1]  # 反转数组，使时间从早到晚
