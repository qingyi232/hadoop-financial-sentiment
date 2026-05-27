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

class SentimentAnalyzer:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        self.sentiment_model = None
        self.sentiment_lexicon = self.load_sentiment_lexicon()
        self.trend_analyzer = TrendAnalyzer()
        self.hot_topic_detector = HotTopicDetector()
        self.entity_extractor = EntityExtractor()
        
        self.load_model()
        
    def load_sentiment_lexicon(self):
        lexicon = {
            'positive': [
                '上涨', '增长', '利好', '突破', '创新高', '强势', '看好', '推荐',
                '买入', '增持', '优秀', '强劲', '繁荣', '牛市', '盈利', '收益',
                '上涨', '攀升', '反弹', '回升', '上涨', '增长', '提升', '改善',
                '积极', '乐观', '正面', '成功', '胜利', '领先', '优势', '机遇',
                '稳健', '健康', '持续', '扩大', '增加', '提高', '增强', '提振',
                '复苏', '回暖', '向好', '转好', '好转', '向好', '积极', '正面',
                '强劲', '优异', '出色', '卓越', '杰出', '优秀', '良好', '稳健',
                '增长', '上涨', '攀升', '提升', '改善', '提高', '增强', '扩大',
                '繁荣', '兴旺', '发达', '发达', '兴盛', '昌盛', '富强', '强盛',
                '稳定', '平稳', '持续', '延续', '保持', '维持', '巩固', '加强'
            ],
            'negative': [
                '下跌', '暴跌', '利空', '跌破', '创新低', '弱势', '看空', '不推荐',
                '卖出', '减持', '糟糕', '疲软', '萧条', '熊市', '亏损', '损失',
                '下跌', '下滑', '跳水', '暴跌', '下跌', '下降', '恶化', '衰退',
                '消极', '悲观', '负面', '失败', '失利', '落后', '劣势', '风险',
                '下滑', '下跌', '暴跌', '跳水', '暴跌', '暴跌', '暴跌', '暴跌',
                '疲软', '低迷', '萎缩', '收缩', '减少', '下降', '降低', '削弱',
                '衰退', '萧条', '不景气', '低迷', '疲软', '萎缩', '收缩', '减少',
                '恶化', '变差', '转差', '变坏', '转坏', '恶化', '恶化', '恶化',
                '风险', '危机', '困难', '挑战', '压力', '负担', '问题', '隐患',
                '担忧', '忧虑', '恐慌', '恐惧', '不安', '焦虑', '紧张', '担忧'
            ],
            'positive_weighted': {
                '暴涨': 2.0, '大涨': 1.5, '飙升': 2.0, '暴涨': 2.0,
                '大幅上涨': 1.5, '强劲上涨': 1.5, '显著上涨': 1.5,
                '持续上涨': 1.2, '稳步上涨': 1.2, '稳步增长': 1.2,
                '大幅增长': 1.5, '显著增长': 1.5, '强劲增长': 1.5,
                '创新高': 1.5, '突破': 1.3, '突破': 1.3,
                '强势': 1.2, '强劲': 1.2, '优异': 1.3, '出色': 1.3,
                '繁荣': 1.3, '牛市': 1.3, '盈利': 1.2, '收益': 1.2
            },
            'negative_weighted': {
                '暴跌': 2.0, '大跌': 1.5, '跳水': 2.0, '暴跌': 2.0,
                '大幅下跌': 1.5, '急剧下跌': 1.5, '暴跌': 1.5,
                '持续下跌': 1.2, '持续下滑': 1.2, '持续走低': 1.2,
                '大幅下滑': 1.5, '显著下滑': 1.5, '急剧下滑': 1.5,
                '创新低': 1.5, '跌破': 1.3, '跌破': 1.3,
                '弱势': 1.2, '疲软': 1.2, '糟糕': 1.3, '恶劣': 1.3,
                '萧条': 1.3, '熊市': 1.3, '亏损': 1.2, '损失': 1.2
            }
        }
        return lexicon
        
    def load_model(self):
        model_path = self.config.get('sentiment.model_path', './models/sentiment_model.pkl')
        
        if os.path.exists(model_path):
            try:
                import pickle
                with open(model_path, 'rb') as f:
                    self.sentiment_model = pickle.load(f)
                self.logger.info("情感分析模型加载成功")
            except Exception as e:
                self.logger.warning(f"情感分析模型加载失败，使用词典方法: {str(e)}")
        else:
            self.logger.info("使用词典方法进行情感分析")
            
    def start(self):
        self.running = True
        self.logger.info("启动舆情分析引擎...")
        
        self.analyzer_thread = threading.Thread(
            target=self.run_analysis,
            daemon=True
        )
        self.analyzer_thread.start()
        
        self.logger.info("舆情分析引擎启动完成")
        
    def stop(self):
        self.running = False
        self.logger.info("停止舆情分析引擎...")
        
    def run_analysis(self):
        while self.running:
            try:
                self.analyze_social_media()
                self.analyze_news()
                self.generate_sentiment_report()
                
            except Exception as e:
                self.logger.error(f"舆情分析错误: {str(e)}")
                
            time.sleep(300)
            
    def analyze_social_media(self):
        try:
            data_dir = os.path.join('data', 'social_media')
            if not os.path.exists(data_dir):
                return
                
            files = [f for f in os.listdir(data_dir) if f.endswith('.json')]
            
            results = []
            for filename in files[-10:]:
                filepath = os.path.join(data_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                sentiment = self.analyze_sentiment(data.get('content', ''))
                entities = self.entity_extractor.extract_entities(data.get('content', ''))
                events = self.entity_extractor.extract_events(data.get('content', ''))
                
                result = {
                    'id': data.get('id', ''),
                    'content': data.get('content', ''),
                    'sentiment': sentiment['label'],
                    'score': sentiment['score'],
                    'timestamp': data.get('timestamp', ''),
                    'platform': data.get('platform', ''),
                    'likes': data.get('likes', 0),
                    'comments': data.get('comments', 0),
                    'entities': entities,
                    'events': events
                }
                results.append(result)
                
            self.save_analysis_results(results, 'social_media')
            
        except Exception as e:
            self.logger.error(f"分析社交媒体数据失败: {str(e)}")
            
    def analyze_news(self):
        try:
            data_dir = os.path.join('data', 'news')
            if not os.path.exists(data_dir):
                return
                
            files = [f for f in os.listdir(data_dir) if f.endswith('.json')]
            
            results = []
            for filename in files[-10:]:
                filepath = os.path.join(data_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                sentiment = self.analyze_sentiment(data.get('content', '') + ' ' + data.get('title', ''))
                
                result = {
                    'id': data.get('id', ''),
                    'title': data.get('title', ''),
                    'content': data.get('content', ''),
                    'sentiment': sentiment['label'],
                    'score': sentiment['score'],
                    'timestamp': data.get('timestamp', ''),
                    'source': data.get('platform', '')
                }
                results.append(result)
                
            self.save_analysis_results(results, 'news')
            
        except Exception as e:
            self.logger.error(f"分析新闻数据失败: {str(e)}")
            
    def analyze_sentiment(self, text):
        if not text:
            return {'label': 'neutral', 'score': 0.0}
            
        if self.sentiment_model:
            try:
                return self.predict_with_model(text)
            except Exception as e:
                self.logger.warning(f"模型预测失败，使用词典方法: {str(e)}")
                
        return self.predict_with_lexicon(text)
        
    def predict_with_model(self, text):
        features = self.extract_features(text)
        prediction = self.sentiment_model.predict([features])[0]
        probability = self.sentiment_model.predict_proba([features])[0]
        
        labels = ['negative', 'neutral', 'positive']
        label = labels[prediction]
        score = float(probability[prediction])
        
        return {'label': label, 'score': score}
        
    def predict_with_lexicon(self, text):
        positive_score = 0.0
        negative_score = 0.0
        
        for word in self.sentiment_lexicon['positive']:
            count = text.count(word)
            positive_score += count
        
        for word in self.sentiment_lexicon['negative']:
            count = text.count(word)
            negative_score += count
        
        for word, weight in self.sentiment_lexicon['positive_weighted'].items():
            count = text.count(word)
            positive_score += count * weight
        
        for word, weight in self.sentiment_lexicon['negative_weighted'].items():
            count = text.count(word)
            negative_score += count * weight
        
        total = positive_score + negative_score
        
        if total == 0:
            return {
                'label': 'neutral',
                'score': 0.5,
                'intensity': 'none',
                'confidence': 0.0
            }
        
        if positive_score > negative_score:
            score = positive_score / total
            intensity, confidence = self.analyze_intensity_and_confidence(score)
            
            if score > 0.85:
                return {
                    'label': 'very_positive',
                    'score': score,
                    'intensity': intensity,
                    'confidence': confidence
                }
            elif score > 0.7:
                return {
                    'label': 'positive',
                    'score': score,
                    'intensity': intensity,
                    'confidence': confidence
                }
            elif score > 0.55:
                return {
                    'label': 'positive',
                    'score': score,
                    'intensity': intensity,
                    'confidence': confidence
                }
            else:
                return {
                    'label': 'neutral',
                    'score': score,
                    'intensity': intensity,
                    'confidence': confidence
                }
        elif negative_score > positive_score:
            score = negative_score / total
            intensity, confidence = self.analyze_intensity_and_confidence(score)
            
            if score > 0.85:
                return {
                    'label': 'very_negative',
                    'score': score,
                    'intensity': intensity,
                    'confidence': confidence
                }
            elif score > 0.7:
                return {
                    'label': 'negative',
                    'score': score,
                    'intensity': intensity,
                    'confidence': confidence
                }
            elif score > 0.55:
                return {
                    'label': 'negative',
                    'score': score,
                    'intensity': intensity,
                    'confidence': confidence
                }
            else:
                return {
                    'label': 'neutral',
                    'score': 1.0 - score,
                    'intensity': intensity,
                    'confidence': confidence
                }
        else:
            return {
                'label': 'neutral',
                'score': 0.5,
                'intensity': 'weak',
                'confidence': 0.5
            }
    
    def analyze_intensity_and_confidence(self, score):
        if score > 0.9:
            intensity = 'very_strong'
            confidence = 0.95
        elif score > 0.8:
            intensity = 'strong'
            confidence = 0.85
        elif score > 0.65:
            intensity = 'moderate'
            confidence = 0.75
        elif score > 0.5:
            intensity = 'weak'
            confidence = 0.65
        else:
            intensity = 'very_weak'
            confidence = 0.55
        
        return intensity, confidence
            
    def extract_features(self, text):
        features = []
        
        features.append(len(text))
        features.append(len(text.split()))
        features.append(text.count('！') + text.count('!'))
        features.append(text.count('？') + text.count('?'))
        
        positive_count = sum(text.count(word) for word in self.sentiment_lexicon['positive'])
        negative_count = sum(text.count(word) for word in self.sentiment_lexicon['negative'])
        
        features.append(positive_count)
        features.append(negative_count)
        
        return features
        
    def save_analysis_results(self, results, data_type):
        try:
            output_dir = os.path.join('data', 'sentiment_analysis')
            os.makedirs(output_dir, exist_ok=True)
            
            filename = f"{data_type}_sentiment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
                
            self.logger.info(f"情感分析结果已保存: {filepath}")
            
        except Exception as e:
            self.logger.error(f"保存分析结果失败: {str(e)}")
            
    def generate_sentiment_report(self):
        try:
            output_dir = os.path.join('data', 'sentiment_analysis')
            if not os.path.exists(output_dir):
                return
                
            files = [f for f in os.listdir(output_dir) if f.endswith('.json')]
            
            all_results = []
            for filename in files[-20:]:
                filepath = os.path.join(output_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    results = json.load(f)
                    all_results.extend(results)
                    
            if not all_results:
                return
                
            sentiment_counts = defaultdict(int)
            sentiment_scores = []
            
            for result in all_results:
                sentiment_counts[result['sentiment']] += 1
                sentiment_scores.append(result['score'])
                
            total = len(all_results)
            
            hot_topics = self.hot_topic_detector.detect_hot_topics(all_results, top_n=10)
            
            report = {
                'report_time': datetime.now().isoformat(),
                'total_analyzed': total,
                'sentiment_distribution': {
                    'positive': sentiment_counts.get('positive', 0),
                    'neutral': sentiment_counts.get('neutral', 0),
                    'negative': sentiment_counts.get('negative', 0)
                },
                'sentiment_percentages': {
                    'positive': sentiment_counts.get('positive', 0) / total * 100 if total > 0 else 0,
                    'neutral': sentiment_counts.get('neutral', 0) / total * 100 if total > 0 else 0,
                    'negative': sentiment_counts.get('negative', 0) / total * 100 if total > 0 else 0
                },
                'average_sentiment_score': np.mean(sentiment_scores) if sentiment_scores else 0.0,
                'trend': self.trend_analyzer.analyze_trend(all_results),
                'hot_topics': hot_topics,
                'topic_analysis': {
                    'total_topics': len(hot_topics),
                    'top_topic': hot_topics[0]['topic'] if hot_topics else None,
                    'most_positive_topic': max(hot_topics, key=lambda x: x['positive_count'])['topic'] if hot_topics else None,
                    'most_negative_topic': max(hot_topics, key=lambda x: x['negative_count'])['topic'] if hot_topics else None
                }
            }
            
            report_dir = os.path.join('data', 'reports')
            os.makedirs(report_dir, exist_ok=True)
            
            report_filename = f"sentiment_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            report_filepath = os.path.join(report_dir, report_filename)
            
            with open(report_filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
                
            self.logger.info(f"舆情分析报告已生成: {report_filepath}")
            
        except Exception as e:
            self.logger.error(f"生成舆情分析报告失败: {str(e)}")

class TrendAnalyzer:
    def __init__(self):
        self.history = []
        
    def analyze_trend(self, results):
        if not results:
            return 'unknown'
            
        current_scores = [r['score'] for r in results]
        current_avg = sum(current_scores) / len(current_scores)
        
        self.history.append(current_avg)
        
        if len(self.history) < 3:
            return 'insufficient_data'
            
        recent = self.history[-3:]
        
        if recent[-1] > recent[-2] > recent[-3]:
            return 'rising'
        elif recent[-1] < recent[-2] < recent[-3]:
            return 'falling'
        else:
            return 'stable'

class HotTopicDetector:
    def __init__(self):
        self.topic_keywords = defaultdict(int)
        self.topic_sentiment = defaultdict(list)
        self.topic_history = []
        
    def extract_keywords(self, text):
        keywords = []
        financial_keywords = [
            '股票', '基金', '投资', '金融', '市场', 'A股', '港股', '美股',
            '上涨', '下跌', '暴涨', '暴跌', '利好', '利空',
            '牛市', '熊市', '盈利', '亏损', '风险', '收益',
            '央行', '政策', '经济', '通胀', '利率', '汇率',
            '科技', '医药', '消费', '新能源', '半导体', '人工智能',
            '银行', '证券', '保险', '地产', '汽车', '白酒'
        ]
        
        for keyword in financial_keywords:
            if keyword in text:
                keywords.append(keyword)
                
        return keywords
    
    def detect_hot_topics(self, results, top_n=10):
        if not results:
            return []
            
        self.topic_keywords = defaultdict(int)
        self.topic_sentiment = defaultdict(list)
        
        for result in results:
            text = result.get('content', '') + ' ' + result.get('title', '')
            keywords = self.extract_keywords(text)
            sentiment = result.get('sentiment', 'neutral')
            score = result.get('score', 0.5)
            
            for keyword in keywords:
                self.topic_keywords[keyword] += 1
                self.topic_sentiment[keyword].append({
                    'sentiment': sentiment,
                    'score': score
                })
        
        sorted_topics = sorted(
            self.topic_keywords.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_n]
        
        hot_topics = []
        for keyword, count in sorted_topics:
            sentiments = self.topic_sentiment[keyword]
            positive_count = sum(1 for s in sentiments if s['sentiment'] == 'positive')
            negative_count = sum(1 for s in sentiments if s['sentiment'] == 'negative')
            avg_score = np.mean([s['score'] for s in sentiments]) if sentiments else 0.5
            
            topic_sentiment = 'positive'
            if negative_count > positive_count:
                topic_sentiment = 'negative'
            elif positive_count > negative_count * 1.5:
                topic_sentiment = 'positive'
            else:
                topic_sentiment = 'neutral'
            
            hot_topics.append({
                'topic': keyword,
                'frequency': count,
                'sentiment': topic_sentiment,
                'positive_count': positive_count,
                'negative_count': negative_count,
                'avg_sentiment_score': avg_score
            })
        
        self.topic_history.append(hot_topics)
        
        return hot_topics
    
    def get_topic_trend(self, topic, window=5):
        if not self.topic_history:
            return 'unknown'
            
        topic_trends = []
        for history in self.topic_history[-window:]:
            for t in history:
                if t['topic'] == topic:
                    topic_trends.append(t['frequency'])
        
        if len(topic_trends) < 2:
            return 'insufficient_data'
        
        if topic_trends[-1] > topic_trends[-2]:
            return 'rising'
        elif topic_trends[-1] < topic_trends[-2]:
            return 'falling'
        else:
            return 'stable'

class EntityExtractor:
    def __init__(self):
        self.stock_entities = {
            '平安银行': '000001', '万科A': '000002', '浦发银行': '600000',
            '招商银行': '600036', '工商银行': '601398', '泸州老窖': '000568',
            '中信证券': '600030', '贵州茅台': '600519', '京东方A': '000725',
            '比亚迪': '002594', '中国平安': '601318', '中国银行': '601988',
            '建设银行': '601939', '农业银行': '601288', '交通银行': '601328'
        }
        
        self.financial_entities = {
            '央行', '证监会', '银保监会', '财政部', '发改委',
            '央行降息', '降准', '加息', '降息', '货币政策',
            'IPO', '新股发行', '配股', '增发', '回购',
            '北向资金', '南向资金', '外资', 'QFII', 'RQFII'
        }
        
        self.industry_entities = {
            '科技', '医药', '消费', '新能源', '半导体', '人工智能',
            '银行', '证券', '保险', '地产', '汽车', '白酒',
            '军工', '化工', '钢铁', '煤炭', '有色金属', '石油'
        }
        
        self.event_keywords = {
            '发布财报': ['财报', '业绩', '净利润', '营收', '同比增长', '环比增长'],
            '政策发布': ['政策', '文件', '发布', '实施', '落地'],
            '重大事件': ['并购', '重组', '停牌', '复牌', '重大事项', '公告'],
            '市场波动': ['暴涨', '暴跌', '跳水', '拉升', '跳水', '震荡']
        }
    
    def extract_entities(self, text):
        entities = {
            'stocks': [],
            'financials': [],
            'industries': [],
            'events': []
        }
        
        for stock_name, stock_code in self.stock_entities.items():
            if stock_name in text:
                entities['stocks'].append({
                    'name': stock_name,
                    'code': stock_code
                })
        
        for entity in self.financial_entities:
            if entity in text:
                entities['financials'].append(entity)
        
        for industry in self.industry_entities:
            if industry in text:
                entities['industries'].append(industry)
        
        for event_type, keywords in self.event_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    if event_type not in [e['type'] for e in entities['events']]:
                        entities['events'].append({
                            'type': event_type,
                            'keyword': keyword
                        })
                    break
        
        return entities
    
    def extract_events(self, text):
        events = []
        
        for event_type, keywords in self.event_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    events.append({
                        'type': event_type,
                        'keyword': keyword,
                        'timestamp': datetime.now().isoformat()
                    })
                    break
        
        return events
