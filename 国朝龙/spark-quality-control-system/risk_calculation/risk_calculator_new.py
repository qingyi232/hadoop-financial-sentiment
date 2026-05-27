#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
金融风险指标计算模块
负责人: 徐峥
功能: 计算金融市场的各类风险指标，基于舆情和市场数据进行风险评估和预警
"""

import logging
import threading
import time
import json
import os
from datetime import datetime, timedelta
import numpy as np
from collections import defaultdict, deque

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RiskConfig:
    """风险计算配置类"""
    def __init__(self):
        # VaR计算配置
        self.var_confidence = 0.95
        self.time_horizon = 1
        self.volatility_window = 30
        
        # 风险等级划分配置
        self.risk_level_thresholds = {
            'high': 70,
            'medium': 40,
            'low': 0
        }
        
        # 信用风险配置
        self.source_weights = {
            'news': 1.5,
            'social_media': 1.0,
            'forum': 0.8
        }
        self.negative_sentiment_threshold = 0.3
        
        # 流动性风险配置
        self.liquidity_weights = {
            'volume_volatility': 0.4,
            'turnover': 0.3,
            'bid_ask_spread': 0.3
        }
        self.normal_turnover = 0.02
        
        # 风险报告配置
        self.report_generation_interval = 300  # 5分钟
        self.historical_data_retention = 365  # 保留365天的历史数据

class RiskDataStorage:
    """风险数据存储类"""
    def __init__(self, config):
        self.config = config
        self.risk_metrics_history = defaultdict(deque)
        self.report_history = deque(maxlen=100)  # 保留最近100份报告
        
        # 初始化数据存储目录
        self.data_dir = os.path.join('data', 'risk_calculation')
        os.makedirs(self.data_dir, exist_ok=True)
        
        # 初始化报告存储目录
        self.report_dir = os.path.join('data', 'reports')
        os.makedirs(self.report_dir, exist_ok=True)
    
    def store_risk_metrics(self, metrics, timestamp=None):
        """存储风险指标数据"""
        if timestamp is None:
            timestamp = datetime.now()
        
        # 添加时间戳
        metrics['timestamp'] = timestamp.isoformat()
        
        # 存储到内存
        self.risk_metrics_history[timestamp.date()].append(metrics)
        
        # 存储到文件
        filename = f"risk_metrics_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.data_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)
    
    def store_risk_report(self, report):
        """存储风险报告"""
        # 存储到内存
        self.report_history.append(report)
        
        # 存储到文件
        report_time = datetime.fromisoformat(report['report_time'])
        filename = f"risk_report_{report_time.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.report_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    
    def get_historical_metrics(self, start_date, end_date):
        """获取历史风险指标数据"""
        historical_data = []
        current_date = start_date
        
        while current_date <= end_date:
            if current_date in self.risk_metrics_history:
                historical_data.extend(self.risk_metrics_history[current_date])
            current_date += timedelta(days=1)
        
        return historical_data

class MarketRiskCalculator:
    """市场风险计算类"""
    def __init__(self, config, data_storage):
        self.config = config
        self.data_storage = data_storage
    
    def calculate_returns(self, prices):
        """计算收益率序列"""
        if len(prices) < 2:
            return []
            
        returns = []
        for i in range(1, len(prices)):
            ret = (prices[i] - prices[i-1]) / prices[i-1]
            returns.append(ret)
        
        return returns
    
    def calculate_var(self, prices, confidence=None):
        """计算风险价值(Value at Risk)"""
        if confidence is None:
            confidence = self.config.var_confidence
        
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        var_percentile = (1 - confidence) * 100
        var = np.percentile(returns, var_percentile)
        
        return abs(var)
    
    def calculate_cvar(self, prices, confidence=None):
        """计算条件风险价值(Conditional Value at Risk)"""
        if confidence is None:
            confidence = self.config.var_confidence
        
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        var = self.calculate_var(prices, confidence)
        cvar = np.mean([r for r in returns if r <= -var])
        
        return abs(cvar)
    
    def calculate_volatility(self, prices, window=None):
        """计算波动率"""
        if window is None:
            window = self.config.volatility_window
        
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        
        if len(returns) < window:
            window = len(returns)
            
        recent_returns = returns[-window:]
        volatility = np.std(recent_returns) * np.sqrt(252)  # 年化波动率
        
        return volatility
    
    def calculate_beta(self, prices, market_prices):
        """计算贝塔系数"""
        if len(prices) < 2 or len(market_prices) < 2:
            return 1.0
            
        stock_returns = self.calculate_returns(prices)
        market_returns = self.calculate_returns(market_prices)
        
        # 确保两个收益率序列长度相同
        min_length = min(len(stock_returns), len(market_returns))
        stock_returns = stock_returns[-min_length:]
        market_returns = market_returns[-min_length:]
        
        if len(stock_returns) < 2:
            return 1.0
            
        covariance = np.cov(stock_returns, market_returns)[0][1]
        market_variance = np.var(market_returns)
        
        if market_variance == 0:
            return 1.0
            
        beta = covariance / market_variance
        
        return beta
    
    def calculate_max_drawdown(self, prices):
        """计算最大回撤"""
        if len(prices) < 2:
            return 0.0
            
        returns = self.calculate_returns(prices)
        returns_array = np.array(returns)
        cumulative_returns = np.cumprod(1 + returns_array)
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - running_max) / running_max
        
        max_drawdown = np.min(drawdown)
        
        return abs(max_drawdown)
    
    def calculate_sharpe_ratio(self, prices, risk_free_rate=0.03):
        """计算夏普比率"""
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
        """计算索提诺比率"""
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
    
    def calculate_market_risk(self, stock_data, market_data):
        """计算市场风险指标"""
        market_risk_results = []
        
        for stock_code, stock_prices in stock_data.items():
            if len(stock_prices) < 2:
                continue
                
            # 获取市场基准数据
            market_prices = market_data.get('benchmark', [])
            
            # 计算各项风险指标
            var = self.calculate_var(stock_prices)
            cvar = self.calculate_cvar(stock_prices)
            volatility = self.calculate_volatility(stock_prices)
            beta = self.calculate_beta(stock_prices, market_prices)
            max_drawdown = self.calculate_max_drawdown(stock_prices)
            sharpe_ratio = self.calculate_sharpe_ratio(stock_prices)
            sortino_ratio = self.calculate_sortino_ratio(stock_prices)
            
            # 计算综合市场风险得分
            # 权重：波动率40%，最大回撤30%，beta系数30%
            market_risk_score = min(100, (volatility * 200 * 0.4) + (max_drawdown * 300 * 0.3) + (abs(beta - 1) * 100 * 0.3))
            
            # 确定风险等级
            risk_level = self._get_risk_level(market_risk_score)
            
            market_risk_results.append({
                'stock_code': stock_code,
                'var': var,
                'cvar': cvar,
                'volatility': volatility,
                'beta': beta,
                'max_drawdown': max_drawdown,
                'sharpe_ratio': sharpe_ratio,
                'sortino_ratio': sortino_ratio,
                'market_risk_score': market_risk_score,
                'risk_level': risk_level,
                'timestamp': datetime.now().isoformat()
            })
        
        return market_risk_results
    
    def _get_risk_level(self, score):
        """根据分数获取风险等级"""
        if score > self.config.risk_level_thresholds['high']:
            return 'high'
        elif score > self.config.risk_level_thresholds['medium']:
            return 'medium'
        else:
            return 'low'

class CreditRiskCalculator:
    """信用风险计算类"""
    def __init__(self, config, data_storage):
        self.config = config
        self.data_storage = data_storage
    
    def calculate_credit_risk(self, sentiment_data):
        """基于舆情数据计算信用风险"""
        # 计算不同来源的负面情绪比例
        source_negative_ratios = {}
        total_weight = 0.0
        weighted_negative_score = 0.0
        
        for source, data in sentiment_data.items():
            if not data:
                continue
                
            # 计算该来源的负面情绪比例
            negative_count = 0
            total_count = len(data)
            
            for item in data:
                sentiment = item.get('sentiment', 'neutral')
                sentiment_score = item.get('sentiment_score', 0.0)
                
                if sentiment == 'negative' or sentiment_score < -0.3:
                    negative_count += 1
            
            if total_count > 0:
                negative_ratio = negative_count / total_count
                source_negative_ratios[source] = negative_ratio
                
                # 计算加权负面情绪得分
                weight = self.config.source_weights.get(source, 1.0)
                weighted_negative_score += negative_ratio * weight
                total_weight += weight
        
        if total_weight == 0:
            return None
        
        # 计算综合负面情绪比例
        overall_negative_ratio = weighted_negative_score / total_weight
        
        # 计算信用风险得分
        credit_risk_score = min(100, overall_negative_ratio * 150)  # 放大比例，使风险得分更敏感
        
        # 确定风险等级
        risk_level = self._get_risk_level(credit_risk_score)
        
        return {
            'type': 'credit_risk',
            'negative_sentiment_ratios': source_negative_ratios,
            'overall_negative_ratio': overall_negative_ratio,
            'credit_risk_score': credit_risk_score,
            'risk_level': risk_level,
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_risk_level(self, score):
        """根据分数获取风险等级"""
        if score > self.config.risk_level_thresholds['high']:
            return 'high'
        elif score > self.config.risk_level_thresholds['medium']:
            return 'medium'
        else:
            return 'low'

class LiquidityRiskCalculator:
    """流动性风险计算类"""
    def __init__(self, config, data_storage):
        self.config = config
        self.data_storage = data_storage
    
    def calculate_liquidity_risk(self, liquidity_data):
        """计算流动性风险"""
        if not liquidity_data or len(liquidity_data) < 2:
            return None
        
        # 提取各项流动性指标
        volumes = [item.get('volume', 0) for item in liquidity_data]
        turnovers = [item.get('turnover', 0.0) for item in liquidity_data]
        bid_ask_spreads = [item.get('bid_ask_spread', 0.001) for item in liquidity_data]
        
        # 计算成交量波动率
        avg_volume = np.mean(volumes)
        volume_volatility = np.std(volumes) / avg_volume if avg_volume > 0 else 0
        
        # 计算平均换手率
        avg_turnover = np.mean(turnovers)
        
        # 计算平均买卖价差
        avg_bid_ask_spread = np.mean(bid_ask_spreads)
        
        # 计算各项风险得分
        volume_risk = min(100, volume_volatility * 100)
        turnover_risk = min(100, max(0, (self.config.normal_turnover - avg_turnover) / self.config.normal_turnover * 100))
        spread_risk = min(100, avg_bid_ask_spread * 10000)  # 放大价差，使风险得分更敏感
        
        # 计算综合流动性风险得分
        liquidity_risk_score = (
            volume_risk * self.config.liquidity_weights['volume_volatility'] +
            turnover_risk * self.config.liquidity_weights['turnover'] +
            spread_risk * self.config.liquidity_weights['bid_ask_spread']
        )
        
        # 确定风险等级
        risk_level = self._get_risk_level(liquidity_risk_score)
        
        return {
            'type': 'liquidity_risk',
            'average_volume': avg_volume,
            'volume_volatility': volume_volatility,
            'average_turnover': avg_turnover,
            'average_bid_ask_spread': avg_bid_ask_spread,
            'liquidity_risk_score': liquidity_risk_score,
            'risk_level': risk_level,
            'analyzed_period': len(liquidity_data),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_risk_level(self, score):
        """根据分数获取风险等级"""
        if score > self.config.risk_level_thresholds['high']:
            return 'high'
        elif score > self.config.risk_level_thresholds['medium']:
            return 'medium'
        else:
            return 'low'

class OperationalRiskCalculator:
    """操作风险计算类"""
    def __init__(self, config, data_storage):
        self.config = config
        self.data_storage = data_storage
    
    def calculate_operational_risk(self, operational_data):
        """计算操作风险"""
        # 基于系统运行状况和历史操作失误数据计算操作风险
        # 这里简化处理，使用默认值
        operational_risk_score = 25.5
        
        # 确定风险等级
        risk_level = self._get_risk_level(operational_risk_score)
        
        return {
            'type': 'operational_risk',
            'operational_risk_score': operational_risk_score,
            'risk_level': risk_level,
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_risk_level(self, score):
        """根据分数获取风险等级"""
        if score > self.config.risk_level_thresholds['high']:
            return 'high'
        elif score > self.config.risk_level_thresholds['medium']:
            return 'medium'
        else:
            return 'low'

class SystemicRiskCalculator:
    """系统性风险计算类"""
    def __init__(self, config, data_storage):
        self.config = config
        self.data_storage = data_storage
    
    def calculate_systemic_risk(self, market_data):
        """计算系统性风险"""
        # 基于市场整体状况和宏观经济数据计算系统性风险
        systemic_risk_score = 40.2  # 默认值
        
        # 尝试从市场数据中获取更多信息来更新系统性风险
        try:
            if market_data and 'market_volatility' in market_data:
                market_volatility = market_data['market_volatility']
                systemic_risk_score = min(100, market_volatility * 5000)  # 放大比例
        except Exception as e:
            logger.warning(f"计算系统性风险失败，使用默认值: {str(e)}")
        
        # 确定风险等级
        risk_level = self._get_risk_level(systemic_risk_score)
        
        return {
            'type': 'systemic_risk',
            'systemic_risk_score': systemic_risk_score,
            'risk_level': risk_level,
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_risk_level(self, score):
        """根据分数获取风险等级"""
        if score > self.config.risk_level_thresholds['high']:
            return 'high'
        elif score > self.config.risk_level_thresholds['medium']:
            return 'medium'
        else:
            return 'low'

class RiskAlertGenerator:
    """风险预警生成类"""
    def __init__(self, config):
        self.config = config
    
    def generate_alerts(self, risk_data):
        """生成风险预警"""
        alerts = []
        
        # 检查市场风险
        for market_risk in risk_data.get('market_risks', []):
            if market_risk['risk_level'] == 'high':
                alerts.append(self._create_alert(
                    f"stock_{market_risk['stock_code']}",
                    'market_risk',
                    'high',
                    f"个股 {market_risk['stock_code']} 风险水平过高",
                    f"个股 {market_risk['stock_code']} 风险等级为高风险，建议关注其风险变化。"
                ))
        
        # 检查信用风险
        credit_risk = risk_data.get('credit_risk')
        if credit_risk and credit_risk['risk_level'] in ['high', 'medium']:
            alerts.append(self._create_alert(
                'credit_risk',
                'credit_risk',
                credit_risk['risk_level'],
                f"{credit_risk['risk_level']} 信用风险警报",
                f"当前信用风险等级为{credit_risk['risk_level']}风险，建议加强信用风险监控。"
            ))
        
        # 检查流动性风险
        liquidity_risk = risk_data.get('liquidity_risk')
        if liquidity_risk and liquidity_risk['risk_level'] in ['high', 'medium']:
            alerts.append(self._create_alert(
                'liquidity_risk',
                'liquidity_risk',
                liquidity_risk['risk_level'],
                f"{liquidity_risk['risk_level']} 流动性风险警报",
                f"当前流动性风险等级为{liquidity_risk['risk_level']}风险，建议关注市场流动性变化。"
            ))
        
        # 检查操作风险
        operational_risk = risk_data.get('operational_risk')
        if operational_risk and operational_risk['risk_level'] == 'high':
            alerts.append(self._create_alert(
                'operational_risk',
                'operational_risk',
                'high',
                "高操作风险警报",
                "当前操作风险等级为高风险，建议检查系统运行状况。"
            ))
        
        # 检查系统性风险
        systemic_risk = risk_data.get('systemic_risk')
        if systemic_risk and systemic_risk['risk_level'] in ['high', 'medium']:
            alerts.append(self._create_alert(
                'systemic_risk',
                'systemic_risk',
                systemic_risk['risk_level'],
                f"{systemic_risk['risk_level']} 系统性风险警报",
                f"当前系统性风险等级为{systemic_risk['risk_level']}风险，建议关注宏观经济政策变化。"
            ))
        
        return alerts
    
    def _create_alert(self, alert_id, type, level, title, description):
        """创建风险预警"""
        return {
            'alert_id': f"{alert_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'type': type,
            'level': level,
            'title': title,
            'description': description,
            'timestamp': datetime.now().isoformat(),
            'status': 'new'
        }

class RiskReportGenerator:
    """风险报告生成类"""
    def __init__(self, config, data_storage):
        self.config = config
        self.data_storage = data_storage
        self.alert_generator = RiskAlertGenerator(config)
    
    def generate_report(self, risk_data):
        """生成风险报告"""
        report = {
            'report_time': datetime.now().isoformat(),
            'market_risks': risk_data.get('market_risks', []),
            'credit_risk': risk_data.get('credit_risk'),
            'liquidity_risk': risk_data.get('liquidity_risk'),
            'operational_risk': risk_data.get('operational_risk'),
            'systemic_risk': risk_data.get('systemic_risk'),
            'overall_risk_level': 'unknown',
            'risk_alerts': [],
            'risk_summary': '',
            'recommendations': []
        }
        
        # 计算整体风险等级
        report['overall_risk_level'] = self._calculate_overall_risk_level(report)
        
        # 生成风险预警
        report['risk_alerts'] = self.alert_generator.generate_alerts(report)
        
        # 生成风险摘要
        report['risk_summary'] = self._generate_risk_summary(report)
        
        # 生成风险建议
        report['recommendations'] = self._generate_recommendations(report)
        
        # 存储风险报告
        self.data_storage.store_risk_report(report)
        
        return report
    
    def _calculate_overall_risk_level(self, report):
        """计算整体风险等级"""
        high_risk_count = 0
        medium_risk_count = 0
        
        # 统计市场风险
        for market_risk in report['market_risks']:
            if market_risk['risk_level'] == 'high':
                high_risk_count += 1
            elif market_risk['risk_level'] == 'medium':
                medium_risk_count += 1
        
        # 统计其他风险
        for risk_type in ['credit_risk', 'liquidity_risk', 'operational_risk', 'systemic_risk']:
            risk = report[risk_type]
            if risk and risk['risk_level'] == 'high':
                high_risk_count += 1
            elif risk and risk['risk_level'] == 'medium':
                medium_risk_count += 1
        
        # 确定整体风险等级
        if high_risk_count >= 3:
            return 'high'
        elif high_risk_count >= 1 or medium_risk_count >= 3:
            return 'medium'
        else:
            return 'low'
    
    def _generate_risk_summary(self, report):
        """生成风险摘要"""
        summary = f"本报告生成于 {report['report_time']}，涵盖了市场风险、信用风险、流动性风险、操作风险和系统性风险五个方面。"
        summary += f" 当前整体风险等级为 {report['overall_risk_level']}，"
        summary += f" 共生成 {len(report['risk_alerts'])} 条风险预警。"
        
        # 添加各风险类型的简要描述
        risk_types = ['market_risks', 'credit_risk', 'liquidity_risk', 'operational_risk', 'systemic_risk']
        for risk_type in risk_types:
            risk = report[risk_type]
            if risk_type == 'market_risks':
                if risk:
                    high_risk_stocks = [r['stock_code'] for r in risk if r['risk_level'] == 'high']
                    if high_risk_stocks:
                        summary += f" 发现 {len(high_risk_stocks)} 只高风险个股: {', '.join(high_risk_stocks)}。"
            else:
                if risk:
                    summary += f" {risk_type} 风险等级为 {risk['risk_level']}。"
        
        return summary
    
    def _generate_recommendations(self, report):
        """生成风险建议"""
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
        credit_risk = report['credit_risk']
        if credit_risk and credit_risk['risk_level'] in ['high', 'medium']:
            recommendations.append("4. 关注信用风险较高的行业和企业，避免信用债投资")
        
        liquidity_risk = report['liquidity_risk']
        if liquidity_risk and liquidity_risk['risk_level'] in ['high', 'medium']:
            recommendations.append("5. 保持充足的流动性储备，避免流动性紧张")
        
        systemic_risk = report['systemic_risk']
        if systemic_risk and systemic_risk['risk_level'] in ['high', 'medium']:
            recommendations.append("6. 关注宏观经济政策变化，做好系统性风险防范")
        
        return recommendations

class RiskDataLoader:
    """风险数据加载类"""
    def __init__(self):
        pass
    
    def load_market_data(self):
        """加载市场数据"""
        market_data = {
            'stocks': {},
            'benchmark': []
        }
        
        try:
            market_dir = os.path.join('data', 'market')
            if os.path.exists(market_dir):
                files = [f for f in os.listdir(market_dir) if f.endswith('.json')]
                files.sort()
                
                for filename in files[-100:]:  # 只加载最近100个文件
                    filepath = os.path.join(market_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                        # 假设文件中包含股票代码和价格数据
                        stock_code = data.get('stock_code', 'unknown')
                        price = data.get('price', 0.0)
                        
                        if stock_code not in market_data['stocks']:
                            market_data['stocks'][stock_code] = []
                        market_data['stocks'][stock_code].append(price)
                        
                        # 假设市场基准数据存储在同一文件中
                        benchmark_price = data.get('benchmark_price', 0.0)
                        if benchmark_price > 0:
                            market_data['benchmark'].append(benchmark_price)
        except Exception as e:
            logger.error(f"加载市场数据失败: {str(e)}")
        
        return market_data
    
    def load_sentiment_data(self):
        """加载舆情数据"""
        sentiment_data = {
            'news': [],
            'social_media': [],
            'forum': []
        }
        
        try:
            sentiment_dir = os.path.join('data', 'sentiment_analysis')
            if os.path.exists(sentiment_dir):
                files = [f for f in os.listdir(sentiment_dir) if f.endswith('.json')]
                files.sort(reverse=True)  # 按时间倒序
                
                for filename in files[:15]:  # 只加载最近15个文件
                    filepath = os.path.join(sentiment_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        results = json.load(f)
                        
                        # 确定数据来源
                        source = 'social_media'  # 默认来源
                        if 'news' in filename:
                            source = 'news'
                        elif 'forum' in filename:
                            source = 'forum'
                        
                        sentiment_data[source].extend(results)
        except Exception as e:
            logger.error(f"加载舆情数据失败: {str(e)}")
        
        return sentiment_data
    
    def load_liquidity_data(self):
        """加载流动性数据"""
        liquidity_data = []
        
        try:
            market_dir = os.path.join('data', 'market')
            if os.path.exists(market_dir):
                files = [f for f in os.listdir(market_dir) if f.endswith('.json')]
                files.sort(reverse=True)
                
                for filename in files[:30]:  # 只加载最近30个文件
                    filepath = os.path.join(market_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        liquidity_data.append({
                            'volume': data.get('volume', 0),
                            'turnover': data.get('turnover', 0.0),
                            'bid_ask_spread': data.get('bid_ask_spread', 0.001),
                            'timestamp': data.get('timestamp', datetime.now().isoformat())
                        })
        except Exception as e:
            logger.error(f"加载流动性数据失败: {str(e)}")
        
        return liquidity_data

class RiskCalculator:
    """风险计算核心类"""
    def __init__(self, config=None):
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        # 检查config类型，如果是ConfigManager对象，则创建RiskConfig实例并从其中获取配置
        if config and hasattr(config, 'get'):
            # 创建RiskConfig实例
            self.config = RiskConfig()
            # 可以从ConfigManager中获取配置值，覆盖默认值
            # 例如：self.config.var_confidence = config.get('risk.var_confidence', 0.95)
            # 这里暂时使用默认值，因为ConfigManager可能没有相应的配置项
        else:
            self.config = config or RiskConfig()
        
        # 初始化数据存储
        self.data_storage = RiskDataStorage(self.config)
        
        # 初始化数据加载器
        self.data_loader = RiskDataLoader()
        
        # 初始化风险计算组件
        self.market_risk_calculator = MarketRiskCalculator(self.config, self.data_storage)
        self.credit_risk_calculator = CreditRiskCalculator(self.config, self.data_storage)
        self.liquidity_risk_calculator = LiquidityRiskCalculator(self.config, self.data_storage)
        self.operational_risk_calculator = OperationalRiskCalculator(self.config, self.data_storage)
        self.systemic_risk_calculator = SystemicRiskCalculator(self.config, self.data_storage)
        
        # 初始化报告生成器
        self.report_generator = RiskReportGenerator(self.config, self.data_storage)
        
        # 初始化线程
        self.calculation_thread = None
    
    def start(self):
        """启动风险计算模块"""
        self.running = True
        self.logger.info("启动金融风险指标计算模块...")
        
        # 启动风险计算线程
        self.calculation_thread = threading.Thread(
            target=self.run_calculation,
            daemon=True
        )
        self.calculation_thread.start()
        
        self.logger.info("金融风险指标计算模块启动完成")
    
    def stop(self):
        """停止风险计算模块"""
        self.running = False
        self.logger.info("停止金融风险指标计算模块...")
        
        if self.calculation_thread and self.calculation_thread.is_alive():
            self.calculation_thread.join(timeout=5.0)
    
    def run_calculation(self):
        """风险计算主循环"""
        while self.running:
            try:
                # 加载数据
                market_data = self.data_loader.load_market_data()
                sentiment_data = self.data_loader.load_sentiment_data()
                liquidity_data = self.data_loader.load_liquidity_data()
                
                # 计算各类风险
                risk_data = {
                    'market_risks': self.market_risk_calculator.calculate_market_risk(
                        market_data['stocks'],
                        {'benchmark': market_data['benchmark']}
                    ),
                    'credit_risk': self.credit_risk_calculator.calculate_credit_risk(sentiment_data),
                    'liquidity_risk': self.liquidity_risk_calculator.calculate_liquidity_risk(liquidity_data),
                    'operational_risk': self.operational_risk_calculator.calculate_operational_risk({}),
                    'systemic_risk': self.systemic_risk_calculator.calculate_systemic_risk(market_data)
                }
                
                # 生成风险报告
                risk_report = self.report_generator.generate_report(risk_data)
                
                # 存储风险指标
                self.data_storage.store_risk_metrics(risk_data)
                
                self.logger.info(f"风险计算完成，生成了 {len(risk_report['risk_alerts'])} 条风险预警")
            except Exception as e:
                self.logger.error(f"风险计算错误: {str(e)}")
            
            # 等待下一次计算
            time.sleep(self.config.report_generation_interval)
    
    def get_current_risk_metrics(self):
        """获取当前风险指标"""
        # 这里简化处理，返回最新的风险指标
        if self.data_storage.report_history:
            return self.data_storage.report_history[-1]
        return None
    
    def get_risk_trend(self, granularity='day', days=30):
        """获取风险趋势数据"""
        # 计算开始日期
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        # 获取历史风险数据
        historical_data = self.data_storage.get_historical_metrics(start_date, end_date)
        
        # 根据粒度处理数据
        trend_data = []
        if granularity == 'day':
            # 按天聚合数据
            daily_data = defaultdict(list)
            for data in historical_data:
                date = datetime.fromisoformat(data['timestamp']).date()
                daily_data[date].append(data)
            
            for date, data_list in sorted(daily_data.items()):
                # 计算每天的平均风险得分
                avg_scores = defaultdict(float)
                for data in data_list:
                    for risk_type in ['market_risks', 'credit_risk', 'liquidity_risk', 'operational_risk', 'systemic_risk']:
                        risk = data.get(risk_type)
                        if risk_type == 'market_risks':
                            for market_risk in risk:
                                avg_scores['market_risk'] += market_risk.get('market_risk_score', 0)
                            if risk:
                                avg_scores['market_risk'] /= len(risk)
                        elif risk:
                            score_key = f"{risk_type}_score"
                            if score_key in risk:
                                avg_scores[risk_type] += risk[score_key]
                
                trend_data.append({
                    'date': date.isoformat(),
                    'market_risk': avg_scores.get('market_risk', 0),
                    'credit_risk': avg_scores.get('credit_risk', 0),
                    'liquidity_risk': avg_scores.get('liquidity_risk', 0),
                    'operational_risk': avg_scores.get('operational_risk', 0),
                    'systemic_risk': avg_scores.get('systemic_risk', 0)
                })
        
        return trend_data
    
    def get_risk_alerts(self, level=None, limit=10):
        """获取风险预警"""
        alerts = []
        
        # 从最近的报告中获取预警
        for report in reversed(self.data_storage.report_history):
            for alert in report['risk_alerts']:
                if not level or alert['level'] == level:
                    alerts.append(alert)
                    if len(alerts) >= limit:
                        break
            if len(alerts) >= limit:
                break
        
        return alerts
