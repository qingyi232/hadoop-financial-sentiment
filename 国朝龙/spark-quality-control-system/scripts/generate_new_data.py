#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
import random
import math
from datetime import datetime, timedelta
import numpy as np

def generate_stock_info():
    stocks = [
        {'code': '000001', 'name': '平安银行', 'sector': '金融', 'market_cap': 2500},
        {'code': '000002', 'name': '万科A', 'sector': '房地产', 'market_cap': 1800},
        {'code': '600000', 'name': '浦发银行', 'sector': '金融', 'market_cap': 2200},
        {'code': '600036', 'name': '招商银行', 'sector': '金融', 'market_cap': 8000},
        {'code': '601398', 'name': '工商银行', 'sector': '金融', 'market_cap': 15000},
        {'code': '000858', 'name': '五粮液', 'sector': '食品饮料', 'market_cap': 6000},
        {'code': '600519', 'name': '贵州茅台', 'sector': '食品饮料', 'market_cap': 25000},
        {'code': '000725', 'name': '京东方A', 'sector': '科技', 'market_cap': 1200},
        {'code': '600276', 'name': '恒瑞医药', 'sector': '医药', 'market_cap': 3500},
        {'code': '600031', 'name': '三一重工', 'sector': '机械', 'market_cap': 1800},
        {'code': '000063', 'name': '中兴通讯', 'sector': '通信', 'market_cap': 900},
        {'code': '600030', 'name': '中信证券', 'sector': '金融', 'market_cap': 3200},
        {'code': '601318', 'name': '中国平安', 'sector': '保险', 'market_cap': 12000},
        {'code': '000568', 'name': '泸州老窖', 'sector': '食品饮料', 'market_cap': 2800},
        {'code': '600887', 'name': '伊利股份', 'sector': '食品饮料', 'market_cap': 2000},
        {'code': '002594', 'name': '比亚迪', 'sector': '汽车', 'market_cap': 7000},
        {'code': '300750', 'name': '宁德时代', 'sector': '新能源', 'market_cap': 9000},
        {'code': '601888', 'name': '中国中免', 'sector': '消费', 'market_cap': 4500},
        {'code': '000333', 'name': '美的集团', 'sector': '家电', 'market_cap': 4200},
        {'code': '002415', 'name': '海康威视', 'sector': '科技', 'market_cap': 3800},
        {'code': '600690', 'name': '海尔智家', 'sector': '家电', 'market_cap': 2100},
        {'code': '000651', 'name': '格力电器', 'sector': '家电', 'market_cap': 1900},
        {'code': '601012', 'name': '隆基绿能', 'sector': '新能源', 'market_cap': 3200},
        {'code': '300015', 'name': '爱尔眼科', 'sector': '医药', 'market_cap': 2800},
        {'code': '002475', 'name': '立讯精密', 'sector': '科技', 'market_cap': 2600},
        {'code': '600900', 'name': '长江电力', 'sector': '公用事业', 'market_cap': 5500},
        {'code': '601319', 'name': '中国人保', 'sector': '保险', 'market_cap': 6800},
        {'code': '000876', 'name': '新希望', 'sector': '农业', 'market_cap': 1200},
        {'code': '002460', 'name': '赣锋锂业', 'sector': '新能源', 'market_cap': 1800},
        {'code': '601919', 'name': '中远海控', 'sector': '航运', 'market_cap': 2900},
        {'code': '600570', 'name': '恒生电子', 'sector': '科技', 'market_cap': 1400},
        {'code': '000768', 'name': '中航西飞', 'sector': '军工', 'market_cap': 2200},
        {'code': '600036', 'name': '招商银行', 'sector': '金融', 'market_cap': 8000},
        {'code': '601888', 'name': '中国中免', 'sector': '消费', 'market_cap': 4500},
        {'code': '002475', 'name': '立讯精密', 'sector': '科技', 'market_cap': 2600},
        {'code': '601318', 'name': '中国平安', 'sector': '保险', 'market_cap': 12000},
        {'code': '600519', 'name': '贵州茅台', 'sector': '食品饮料', 'market_cap': 25000},
        {'code': '000001', 'name': '平安银行', 'sector': '金融', 'market_cap': 2500},
        {'code': '600036', 'name': '招商银行', 'sector': '金融', 'market_cap': 8000},
        {'code': '000725', 'name': '京东方A', 'sector': '科技', 'market_cap': 1200},
        {'code': '002594', 'name': '比亚迪', 'sector': '汽车', 'market_cap': 7000},
        {'code': '300750', 'name': '宁德时代', 'sector': '新能源', 'market_cap': 9000},
        {'code': '601012', 'name': '隆基绿能', 'sector': '新能源', 'market_cap': 3200},
        {'code': '000333', 'name': '美的集团', 'sector': '家电', 'market_cap': 4200},
        {'code': '002415', 'name': '海康威视', 'sector': '科技', 'market_cap': 3800},
        {'code': '600690', 'name': '海尔智家', 'sector': '家电', 'market_cap': 2100},
        {'code': '000651', 'name': '格力电器', 'sector': '家电', 'market_cap': 1900},
        {'code': '300015', 'name': '爱尔眼科', 'sector': '医药', 'market_cap': 2800},
        {'code': '000063', 'name': '中兴通讯', 'sector': '通信', 'market_cap': 900},
        {'code': '600031', 'name': '三一重工', 'sector': '机械', 'market_cap': 1800},
        {'code': '000568', 'name': '泸州老窖', 'sector': '食品饮料', 'market_cap': 2800},
        {'code': '600887', 'name': '伊利股份', 'sector': '食品饮料', 'market_cap': 2000},
        {'code': '601888', 'name': '中国中免', 'sector': '消费', 'market_cap': 4500},
        {'code': '600030', 'name': '中信证券', 'sector': '金融', 'market_cap': 3200},
        {'code': '601398', 'name': '工商银行', 'sector': '金融', 'market_cap': 15000},
        {'code': '600519', 'name': '贵州茅台', 'sector': '食品饮料', 'market_cap': 25000},
        {'code': '000858', 'name': '五粮液', 'sector': '食品饮料', 'market_cap': 6000},
        {'code': '002594', 'name': '比亚迪', 'sector': '汽车', 'market_cap': 7000},
        {'code': '300750', 'name': '宁德时代', 'sector': '新能源', 'market_cap': 9000},
        {'code': '601012', 'name': '隆基绿能', 'sector': '新能源', 'market_cap': 3200},
        {'code': '000333', 'name': '美的集团', 'sector': '家电', 'market_cap': 4200},
        {'code': '002415', 'name': '海康威视', 'sector': '科技', 'market_cap': 3800},
        {'code': '600690', 'name': '海尔智家', 'sector': '家电', 'market_cap': 2100},
        {'code': '000651', 'name': '格力电器', 'sector': '家电', 'market_cap': 1900},
        {'code': '300015', 'name': '爱尔眼科', 'sector': '医药', 'market_cap': 2800},
        {'code': '000063', 'name': '中兴通讯', 'sector': '通信', 'market_cap': 900},
        {'code': '600031', 'name': '三一重工', 'sector': '机械', 'market_cap': 1800},
        {'code': '000568', 'name': '泸州老窖', 'sector': '食品饮料', 'market_cap': 2800},
        {'code': '600887', 'name': '伊利股份', 'sector': '食品饮料', 'market_cap': 2000},
        {'code': '601888', 'name': '中国中免', 'sector': '消费', 'market_cap': 4500},
        {'code': '600030', 'name': '中信证券', 'sector': '金融', 'market_cap': 3200},
        {'code': '601398', 'name': '工商银行', 'sector': '金融', 'market_cap': 15000},
        {'code': '600900', 'name': '长江电力', 'sector': '公用事业', 'market_cap': 5500},
        {'code': '601319', 'name': '中国人保', 'sector': '保险', 'market_cap': 6800},
        {'code': '000876', 'name': '新希望', 'sector': '农业', 'market_cap': 1200},
        {'code': '002460', 'name': '赣锋锂业', 'sector': '新能源', 'market_cap': 1800},
        {'code': '601919', 'name': '中远海控', 'sector': '航运', 'market_cap': 2900},
        {'code': '600570', 'name': '恒生电子', 'sector': '科技', 'market_cap': 1400},
        {'code': '000768', 'name': '中航西飞', 'sector': '军工', 'market_cap': 2200}
    ]
    
    unique_stocks = []
    seen = set()
    for stock in stocks:
        if stock['code'] not in seen:
            seen.add(stock['code'])
            unique_stocks.append(stock)
    
    return unique_stocks

def geometric_brownian_motion(S0, mu, sigma, T, dt):
    N = int(T / dt)
    t = np.linspace(0, T, N)
    W = np.random.standard_normal(size=N)
    W = np.cumsum(W) * np.sqrt(dt)
    X = (mu - 0.5 * sigma**2) * t + sigma * W
    S = S0 * np.exp(X)
    return S

def generate_stock_daily_data(stock_info, days=90):
    base_prices = {
        '金融': 10.0,
        '房地产': 15.0,
        '食品饮料': 50.0,
        '科技': 20.0,
        '医药': 30.0,
        '机械': 8.0,
        '通信': 25.0,
        '保险': 40.0,
        '汽车': 60.0,
        '新能源': 80.0,
        '家电': 35.0,
        '消费': 45.0
    }
    
    S0 = base_prices.get(stock_info['sector'], 20.0)
    mu = random.uniform(0.05, 0.15)
    sigma = random.uniform(0.2, 0.4)
    
    prices = geometric_brownian_motion(S0, mu, sigma, days, 1)
    
    daily_data = []
    for i, price in enumerate(prices):
        trade_date = (datetime.now() - timedelta(days=days-i)).strftime('%Y-%m-%d')
        
        high_price = price * random.uniform(1.0, 1.03)
        low_price = price * random.uniform(0.97, 1.0)
        open_price = random.uniform(low_price, high_price)
        close_price = price
        
        volume = random.randint(500000, 50000000)
        turnover = volume * close_price * random.uniform(0.5, 1.5)
        
        if i > 0:
            prev_close = daily_data[i-1]['close_price']
            change_percent = ((close_price - prev_close) / prev_close) * 100
        else:
            change_percent = 0
        
        daily_data.append({
            'stock_code': stock_info['code'],
            'trade_date': trade_date,
            'open_price': round(open_price, 2),
            'close_price': round(close_price, 2),
            'high_price': round(high_price, 2),
            'low_price': round(low_price, 2),
            'volume': volume,
            'turnover': round(turnover, 2),
            'change_percent': round(change_percent, 2)
        })
    
    return daily_data

def generate_sentiment_data(stock_info, days=90):
    sources = ['微博', '微信公众号', '东方财富', '雪球', '同花顺', '新浪财经', '搜狐财经', '网易财经']
    
    sentiment_data = []
    for day in range(days):
        trade_date = (datetime.now() - timedelta(days=days-day)).strftime('%Y-%m-%d')
        daily_count = random.randint(10, 50)
        
        for _ in range(daily_count):
            sentiment_type = random.choices(['positive', 'negative', 'neutral'], weights=[0.4, 0.3, 0.3])[0]
            
            if sentiment_type == 'positive':
                sentiment_score = random.uniform(50, 100)
                templates = [
                    f'{stock_info["name"]}表现强劲，持续看好',
                    f'{stock_info["name"]}突破关键阻力位，前景乐观',
                    f'{stock_info["name"]}利好消息频出，市场情绪高涨',
                    f'{stock_info["name"]}资金持续流入，有望继续上涨',
                    f'{stock_info["name"]}基本面良好，值得长期持有'
                ]
            elif sentiment_type == 'negative':
                sentiment_score = random.uniform(-100, -50)
                templates = [
                    f'{stock_info["name"]}持续下跌，市场情绪悲观',
                    f'{stock_info["name"]}跌破重要支撑位，风险加大',
                    f'{stock_info["name"]}利空消息频出，建议谨慎',
                    f'{stock_info["name"]}资金大幅流出，短期承压',
                    f'{stock_info["name"]}基本面恶化，建议规避'
                ]
            else:
                sentiment_score = random.uniform(-50, 50)
                templates = [
                    f'{stock_info["name"]}震荡整理，等待方向选择',
                    f'{stock_info["name"]}多空博弈，观望为主',
                    f'{stock_info["name"]}消息面平静，等待更多指引',
                    f'{stock_info["name"]}技术面中性，维持震荡',
                    f'{stock_info["name"]}市场观望，等待突破'
                ]
            
            content = random.choice(templates)
            publish_time = datetime.strptime(trade_date, '%Y-%m-%d') + timedelta(
                hours=random.randint(9, 17),
                minutes=random.randint(0, 59)
            )
            
            keywords = [stock_info['name'], stock_info['sector'], '股票', '投资', '行情']
            
            sentiment_data.append({
                'content': content,
                'source': random.choice(sources),
                'sentiment_score': round(sentiment_score, 2),
                'sentiment_label': sentiment_type,
                'publish_time': publish_time.isoformat(),
                'stock_codes': [stock_info['code']],
                'keywords': keywords,
                'likes': random.randint(10, 5000),
                'comments': random.randint(5, 1000),
                'shares': random.randint(2, 500)
            })
    
    return sentiment_data

def calculate_risk_indicators(stock_info, daily_data, sentiment_data):
    risk_indicators = []
    
    for day_data in daily_data:
        trade_date = day_data['trade_date']
        
        prices = [d['close_price'] for d in daily_data if d['trade_date'] <= trade_date]
        if len(prices) < 10:
            continue
        
        returns = np.diff(np.log(prices[-30:]))
        
        volatility = np.std(returns) * np.sqrt(252) if len(returns) > 0 else 0
        
        max_price = max(prices[-30:])
        min_price = min(prices[-30:])
        max_drawdown = ((max_price - min_price) / max_price) * 100 if max_price > 0 else 0
        
        market_returns = np.diff(np.log(prices[-30:]))
        stock_returns = np.diff(np.log(prices[-30:]))
        beta = np.cov(stock_returns, market_returns)[0, 1] / np.var(market_returns) if np.var(market_returns) > 0 else 1
        
        var_95 = np.percentile(returns, 5) * np.sqrt(252) if len(returns) > 0 else 0
        
        day_sentiments = [s['sentiment_score'] for s in sentiment_data 
                         if s['publish_time'].startswith(trade_date)]
        avg_sentiment = np.mean(day_sentiments) if day_sentiments else 0
        
        negative_ratio = len([s for s in day_sentiments if s < 0]) / len(day_sentiments) if day_sentiments else 0
        
        market_risk_score = min(100, volatility * 100 + max_drawdown)
        sentiment_risk_score = min(100, abs(avg_sentiment) + negative_ratio * 50)
        comprehensive_risk_score = (market_risk_score * 0.6 + sentiment_risk_score * 0.4)
        
        if comprehensive_risk_score >= 70:
            risk_level = 'high'
        elif comprehensive_risk_score >= 40:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        risk_indicators.append({
            'stock_code': stock_info['code'],
            'date': trade_date,
            'market_risk_score': round(market_risk_score, 2),
            'sentiment_risk_score': round(sentiment_risk_score, 2),
            'comprehensive_risk_score': round(comprehensive_risk_score, 2),
            'risk_level': risk_level,
            'volatility': round(volatility, 4),
            'max_drawdown': round(max_drawdown, 2),
            'beta': round(beta, 2),
            'var': round(abs(var_95), 4)
        })
    
    return risk_indicators

def generate_alert_records(stock_info, risk_indicators):
    alert_types = [
        {'type': 'price_anomaly', 'level': 'high', 'condition': '价格异常波动'},
        {'type': 'volatility_anomaly', 'level': 'medium', 'condition': '波动率异常'},
        {'type': 'sentiment_anomaly', 'level': 'medium', 'condition': '情绪异常'},
        {'type': 'risk_spike', 'level': 'high', 'condition': '风险急剧上升'},
        {'type': 'volume_anomaly', 'level': 'low', 'condition': '成交量异常'}
    ]
    
    alert_records = []
    for risk_data in risk_indicators:
        if risk_data['risk_level'] == 'high' and random.random() < 0.8:
            alert_type = random.choice(alert_types)
            
            alert_records.append({
                'alert_type': alert_type['type'],
                'alert_level': alert_type['level'],
                'stock_code': stock_info['code'],
                'trigger_condition': alert_type['condition'],
                'trigger_value': risk_data['comprehensive_risk_score'],
                'threshold_value': 70,
                'message': f'{stock_info["name"]}({stock_info["code"]}) {alert_type["condition"]}，综合风险分：{risk_data["comprehensive_risk_score"]:.2f}',
                'status': random.choice(['pending', 'resolved'])
            })
        elif risk_data['risk_level'] == 'medium' and random.random() < 0.5:
            alert_type = random.choice(alert_types)
            
            alert_records.append({
                'alert_type': alert_type['type'],
                'alert_level': alert_type['level'],
                'stock_code': stock_info['code'],
                'trigger_condition': alert_type['condition'],
                'trigger_value': risk_data['comprehensive_risk_score'],
                'threshold_value': 70,
                'message': f'{stock_info["name"]}({stock_info["code"]}) {alert_type["condition"]}，综合风险分：{risk_data["comprehensive_risk_score"]:.2f}',
                'status': random.choice(['pending', 'resolved'])
            })
    
    return alert_records

def generate_hot_events(stock_list):
    event_templates = [
        {
            'title': '央行降准释放流动性',
            'keywords': ['降准', '央行', '流动性', '货币政策'],
            'type': '政策',
            'impact': '全市场'
        },
        {
            'title': '新能源汽车销量创新高',
            'keywords': ['新能源', '汽车', '销量', '增长'],
            'type': '行业',
            'impact': '新能源,汽车'
        },
        {
            'title': '医药行业集采政策落地',
            'keywords': ['医药', '集采', '政策', '降价'],
            'type': '政策',
            'impact': '医药'
        },
        {
            'title': '科技板块持续走强',
            'keywords': ['科技', '芯片', '半导体', '人工智能'],
            'type': '市场',
            'impact': '科技'
        },
        {
            'title': '消费复苏预期增强',
            'keywords': ['消费', '复苏', '经济', '内需'],
            'type': '经济',
            'impact': '消费,食品饮料,家电'
        },
        {
            'title': '金融板块估值修复',
            'keywords': ['金融', '银行', '保险', '券商'],
            'type': '市场',
            'impact': '金融,保险'
        },
        {
            'title': '国际油价大幅波动',
            'keywords': ['油价', '能源', '国际', '大宗商品'],
            'type': '国际',
            'impact': '全市场'
        },
        {
            'title': '房地产政策边际放松',
            'keywords': ['房地产', '政策', '放松', '调控'],
            'type': '政策',
            'impact': '房地产'
        }
    ]
    
    hot_events = []
    for i, template in enumerate(event_templates):
        start_time = (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat()
        end_time = (datetime.now() + timedelta(days=random.randint(1, 10))).isoformat()
        
        impact_stocks = []
        if template['impact'] == '全市场':
            impact_stocks = [s['code'] for s in stock_list[:10]]
        else:
            sectors = template['impact'].split(',')
            for sector in sectors:
                impact_stocks.extend([s['code'] for s in stock_list if s['sector'] == sector][:5])
        
        hot_events.append({
            'event_title': template['title'],
            'keywords': template['keywords'],
            'start_time': start_time,
            'end_time': end_time,
            'affected_stocks': impact_stocks[:10],
            'impact_scope': template['impact'],
            'heat_score': round(random.uniform(70, 100), 2),
            'event_type': template['type'],
            'description': f'{template["title"]}，影响范围：{template["impact"]}，相关股票：{len(impact_stocks)}只'
        })
    
    return hot_events

def main():
    print("开始生成模拟数据...")
    print("="*60)
    
    stock_list = generate_stock_info()
    print(f"✓ 生成股票信息：{len(stock_list)}只股票")
    
    all_daily_data = []
    all_sentiment_data = []
    all_risk_indicators = []
    all_alert_records = []
    
    for i, stock_info in enumerate(stock_list):
        print(f"  处理股票 {i+1}/{len(stock_list)}: {stock_info['name']}({stock_info['code']})")
        
        daily_data = generate_stock_daily_data(stock_info, days=90)
        all_daily_data.extend(daily_data)
        
        sentiment_data = generate_sentiment_data(stock_info, days=90)
        all_sentiment_data.extend(sentiment_data)
        
        risk_indicators = calculate_risk_indicators(stock_info, daily_data, sentiment_data)
        all_risk_indicators.extend(risk_indicators)
        
        alert_records = generate_alert_records(stock_info, risk_indicators)
        all_alert_records.extend(alert_records)
    
    print(f"✓ 生成日行情数据：{len(all_daily_data)}条")
    print(f"✓ 生成舆情数据：{len(all_sentiment_data)}条")
    print(f"✓ 生成风险指标：{len(all_risk_indicators)}条")
    print(f"✓ 生成预警记录：{len(all_alert_records)}条")
    
    hot_events = generate_hot_events(stock_list)
    print(f"✓ 生成热点事件：{len(hot_events)}条")
    
    data_dir = 'data'
    os.makedirs(data_dir, exist_ok=True)
    
    with open(os.path.join(data_dir, 'stock_info.json'), 'w', encoding='utf-8') as f:
        json.dump(stock_list, f, ensure_ascii=False, indent=2)
    
    with open(os.path.join(data_dir, 'stock_daily.json'), 'w', encoding='utf-8') as f:
        json.dump(all_daily_data, f, ensure_ascii=False, indent=2)
    
    with open(os.path.join(data_dir, 'sentiment_data.json'), 'w', encoding='utf-8') as f:
        json.dump(all_sentiment_data, f, ensure_ascii=False, indent=2)
    
    with open(os.path.join(data_dir, 'risk_indicators.json'), 'w', encoding='utf-8') as f:
        json.dump(all_risk_indicators, f, ensure_ascii=False, indent=2)
    
    with open(os.path.join(data_dir, 'alert_records.json'), 'w', encoding='utf-8') as f:
        json.dump(all_alert_records, f, ensure_ascii=False, indent=2)
    
    with open(os.path.join(data_dir, 'hot_events.json'), 'w', encoding='utf-8') as f:
        json.dump(hot_events, f, ensure_ascii=False, indent=2)
    
    print("\n" + "="*60)
    print("数据生成完成！")
    print("="*60)
    print("\n数据统计：")
    print(f"  股票数量：{len(stock_list)}只")
    print(f"  行业分布：{len(set(s['sector'] for s in stock_list))}个行业")
    print(f"  时间范围：90天")
    print(f"  日行情数据：{len(all_daily_data)}条")
    print(f"  舆情数据：{len(all_sentiment_data)}条")
    print(f"  风险指标：{len(all_risk_indicators)}条")
    print(f"  预警记录：{len(all_alert_records)}条")
    print(f"  热点事件：{len(hot_events)}条")
    print(f"\n数据文件已保存到 data/ 目录")

if __name__ == "__main__":
    main()
