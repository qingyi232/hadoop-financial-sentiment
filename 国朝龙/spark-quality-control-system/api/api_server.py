#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import threading
import time
import json
import os
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_file, Response
from flask_cors import CORS
import sqlite3
import io

class APIServer:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        self.host = self.config.get('api.host', '0.0.0.0')
        self.port = self.config.get('api.port', 8000)
        
        self.app = Flask(__name__)
        CORS(self.app)
        
        self.warehouse_manager = None
        self.realtime_processor = None
        self.sentiment_analyzer = None
        self.risk_calculator = None
        self.hdfs_client = None
        self.report_exporter = None
        
        # 初始化导出器
        try:
            from export.report_exporter import ReportExporter
            self.report_exporter = ReportExporter()
        except Exception as e:
            self.logger.warning(f"报告导出器初始化失败: {str(e)}")
        
        self.setup_routes()
        
    def set_warehouse_manager(self, warehouse_manager):
        self.warehouse_manager = warehouse_manager
        
    def set_realtime_processor(self, realtime_processor):
        self.realtime_processor = realtime_processor
        
    def set_sentiment_analyzer(self, sentiment_analyzer):
        self.sentiment_analyzer = sentiment_analyzer
        
    def set_risk_calculator(self, risk_calculator):
        self.risk_calculator = risk_calculator
        
    def set_hdfs_client(self, hdfs_client):
        self.hdfs_client = hdfs_client
        
    def setup_routes(self):
        @self.app.route('/', methods=['GET'])
        def api_home():
            return jsonify({
                'name': '金融市场舆情与投资风险分析系统API',
                'version': '2.0.0',
                'description': '提供金融数据、情感分析、风险计算等API服务',
                'documentation': '/api/docs',
                'endpoints': {
                    'health': '/api/health',
                    'dashboard': '/api/dashboard/*',
                    'stocks': '/api/stocks/*',
                    'sentiment': '/api/sentiment/*',
                    'risk': '/api/risk/*',
                    'alerts': '/api/alerts/*',
                    'events': '/api/events/*',
                    'reports': '/api/reports/*'
                }
            })
        
        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            return jsonify({
                'status': 'healthy',
                'version': '2.0.0',
                'timestamp': datetime.now().isoformat()
            })
        
        @self.app.route('/api/dashboard/kpi', methods=['GET'])
        def get_dashboard_kpi():
            try:
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                today = datetime.now().strftime('%Y-%m-%d')
                
                sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(today)
                risk_summary = self.warehouse_manager.get_risk_summary_by_date(today)
                alerts = self.warehouse_manager.get_alert_records(status='pending', limit=10)
                events = self.warehouse_manager.get_hot_events(limit=5)
                
                return jsonify({
                    'sentiment': {
                        'total_count': sentiment_summary.get('total_count', 0),
                        'avg_score': sentiment_summary.get('avg_sentiment_score', 0),
                        'positive_count': sentiment_summary.get('positive_count', 0),
                        'negative_count': sentiment_summary.get('negative_count', 0),
                        'neutral_count': sentiment_summary.get('neutral_count', 0)
                    },
                    'risk': {
                        'total_count': risk_summary.get('total_count', 0),
                        'avg_score': risk_summary.get('avg_risk_score', 0),
                        'high_count': risk_summary.get('high_count', 0),
                        'medium_count': risk_summary.get('medium_count', 0),
                        'low_count': risk_summary.get('low_count', 0)
                    },
                    'alerts': {
                        'pending_count': len([a for a in alerts if a['status'] == 'pending']),
                        'high_count': len([a for a in alerts if a['alert_level'] == 'high']),
                        'latest_alerts': alerts[:5]
                    },
                    'events': {
                        'total_count': len(events),
                        'hot_events': events
                    }
                })
            except Exception as e:
                self.logger.error(f"获取仪表盘KPI失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/dashboard/risk-trend', methods=['GET'])
        def get_risk_trend():
            try:
                days = int(request.args.get('days', 30))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                from datetime import timedelta
                trend_data = []
                for i in range(days):
                    date = (datetime.now() - timedelta(days=days-i-1)).strftime('%Y-%m-%d')
                    summary = self.warehouse_manager.get_risk_summary_by_date(date)
                    trend_data.append({
                        'date': date,
                        'avg_risk_score': summary.get('avg_risk_score', 0),
                        'high_count': summary.get('high_count', 0),
                        'medium_count': summary.get('medium_count', 0),
                        'low_count': summary.get('low_count', 0)
                    })
                
                return jsonify(trend_data)
            except Exception as e:
                self.logger.error(f"获取风险趋势失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/dashboard/sentiment-distribution', methods=['GET'])
        def get_sentiment_distribution():
            try:
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                today = datetime.now().strftime('%Y-%m-%d')
                summary = self.warehouse_manager.get_sentiment_summary_by_date(today)
                
                return jsonify({
                    'positive': summary.get('positive_count', 0),
                    'negative': summary.get('negative_count', 0),
                    'neutral': summary.get('neutral_count', 0),
                    'total': summary.get('total_count', 0)
                })
            except Exception as e:
                self.logger.error(f"获取舆情分布失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/stocks', methods=['GET'])
        def get_stocks():
            try:
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                stocks = self.warehouse_manager.get_all_stocks()
                return jsonify(stocks)
            except Exception as e:
                self.logger.error(f"获取股票列表失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/stocks/<stock_code>/daily', methods=['GET'])
        def get_stock_daily(stock_code):
            try:
                days = int(request.args.get('days', 30))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                daily_data = self.warehouse_manager.get_stock_daily_data(stock_code, days)
                return jsonify(daily_data)
            except Exception as e:
                self.logger.error(f"获取股票日行情失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/sentiment/data', methods=['GET'])
        def get_sentiment_data():
            try:
                stock_code = request.args.get('stock_code')
                start_date = request.args.get('start_date')
                end_date = request.args.get('end_date')
                limit = int(request.args.get('limit', 100))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                sentiment_data = self.warehouse_manager.get_sentiment_data(
                    stock_code=stock_code,
                    start_date=start_date,
                    end_date=end_date,
                    limit=limit
                )
                return jsonify(sentiment_data)
            except Exception as e:
                self.logger.error(f"获取舆情数据失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/sentiment/trend', methods=['GET'])
        def get_sentiment_trend():
            try:
                days = int(request.args.get('days', 30))
                stock_code = request.args.get('stock_code')
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                trend_data = []
                for i in range(days):
                    date = (datetime.now() - timedelta(days=days-i)).strftime('%Y-%m-%d')
                    summary = self.warehouse_manager.get_sentiment_summary_by_date(date)
                    trend_data.append({
                        'date': date,
                        'avg_score': summary.get('avg_sentiment_score', 0),
                        'positive_count': summary.get('positive_count', 0),
                        'negative_count': summary.get('negative_count', 0),
                        'neutral_count': summary.get('neutral_count', 0)
                    })
                
                return jsonify(trend_data)
            except Exception as e:
                self.logger.error(f"获取舆情趋势失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/risk/indicators', methods=['GET'])
        def get_risk_indicators():
            try:
                stock_code = request.args.get('stock_code')
                days = int(request.args.get('days', 30))
                
                if not stock_code:
                    return jsonify({'error': '股票代码不能为空'}), 400
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                risk_data = self.warehouse_manager.get_risk_indicators(stock_code, days)
                return jsonify(risk_data)
            except Exception as e:
                self.logger.error(f"获取风险指标失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/risk/sector-distribution', methods=['GET'])
        def get_sector_risk_distribution():
            try:
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                distribution = self.warehouse_manager.get_sector_risk_distribution()
                return jsonify(distribution)
            except Exception as e:
                self.logger.error(f"获取行业风险分布失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/alerts', methods=['GET'])
        def get_alerts():
            try:
                status = request.args.get('status')
                alert_level = request.args.get('alert_level')
                limit = int(request.args.get('limit', 50))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                alerts = self.warehouse_manager.get_alert_records(
                    status=status,
                    alert_level=alert_level,
                    limit=limit
                )
                return jsonify(alerts)
            except Exception as e:
                self.logger.error(f"获取预警记录失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/alerts/<int:alert_id>/status', methods=['PUT'])
        def update_alert_status(alert_id):
            try:
                data = request.get_json()
                status = data.get('status')
                resolved_by = data.get('resolved_by')
                
                if not status:
                    return jsonify({'error': '状态不能为空'}), 400
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                success = self.warehouse_manager.update_alert_status(alert_id, status, resolved_by)
                if success:
                    return jsonify({'success': True})
                else:
                    return jsonify({'error': '更新失败'}), 500
            except Exception as e:
                self.logger.error(f"更新预警状态失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/events', methods=['GET'])
        def get_events():
            try:
                limit = int(request.args.get('limit', 20))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                events = self.warehouse_manager.get_hot_events(limit=limit)
                return jsonify(events)
            except Exception as e:
                self.logger.error(f"获取热点事件失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/reports/daily', methods=['GET'])
        def get_daily_report():
            try:
                date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(date)
                risk_summary = self.warehouse_manager.get_risk_summary_by_date(date)
                alerts = self.warehouse_manager.get_alert_records(limit=10)
                events = self.warehouse_manager.get_hot_events(limit=5)
                
                report = {
                    'date': date,
                    'executive_summary': f'本交易日市场整体风险水平为{risk_summary.get("avg_risk_score", 0):.2f}，舆情平均得分为{sentiment_summary.get("avg_sentiment_score", 0):.2f}。',
                    'market_overview': {
                        'sentiment': sentiment_summary,
                        'risk': risk_summary
                    },
                    'high_risk_stocks': [a for a in alerts if a['alert_level'] == 'high'][:5],
                    'hot_events': events,
                    'generated_at': datetime.now().isoformat()
                }
                
                return jsonify(report)
            except Exception as e:
                self.logger.error(f"获取日报失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/reports/weekly', methods=['GET'])
        def get_weekly_report():
            try:
                end_date = datetime.now()
                start_date = end_date - timedelta(days=7)
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                sentiment_trend = []
                risk_trend = []
                
                for i in range(7):
                    date = (start_date + timedelta(days=i)).strftime('%Y-%m-%d')
                    sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(date)
                    risk_summary = self.warehouse_manager.get_risk_summary_by_date(date)
                    
                    sentiment_trend.append({
                        'date': date,
                        'avg_score': sentiment_summary.get('avg_sentiment_score', 0)
                    })
                    risk_trend.append({
                        'date': date,
                        'avg_score': risk_summary.get('avg_risk_score', 0)
                    })
                
                report = {
                    'start_date': start_date.strftime('%Y-%m-%d'),
                    'end_date': end_date.strftime('%Y-%m-%d'),
                    'sentiment_trend': sentiment_trend,
                    'risk_trend': risk_trend,
                    'generated_at': datetime.now().isoformat()
                }
                
                return jsonify(report)
            except Exception as e:
                self.logger.error(f"获取周报失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/reports/custom', methods=['GET'])
        def get_custom_report():
            try:
                start_date = request.args.get('start_date')
                end_date = request.args.get('end_date')
                
                if not start_date or not end_date:
                    return jsonify({'error': '开始日期和结束日期不能为空'}), 400
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                start_dt = datetime.strptime(start_date, '%Y-%m-%d')
                end_dt = datetime.strptime(end_date, '%Y-%m-%d')
                days = (end_dt - start_dt).days + 1
                
                sentiment_trend = []
                risk_trend = []
                
                for i in range(days):
                    date = (start_dt + timedelta(days=i)).strftime('%Y-%m-%d')
                    sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(date)
                    risk_summary = self.warehouse_manager.get_risk_summary_by_date(date)
                    
                    sentiment_trend.append({
                        'date': date,
                        'avg_score': sentiment_summary.get('avg_sentiment_score', 0)
                    })
                    risk_trend.append({
                        'date': date,
                        'avg_score': risk_summary.get('avg_risk_score', 0)
                    })
                
                report = {
                    'start_date': start_date,
                    'end_date': end_date,
                    'sentiment_trend': sentiment_trend,
                    'risk_trend': risk_trend,
                    'generated_at': datetime.now().isoformat()
                }
                
                return jsonify(report)
            except Exception as e:
                self.logger.error(f"获取自定义报告失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/reports/generate', methods=['POST'])
        def generate_report():
            try:
                data = request.get_json()
                report_type = data.get('report_type', 'daily')
                template = data.get('template', 'standard')
                report_date = data.get('report_date', datetime.now().strftime('%Y-%m-%d'))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                # 生成报告内容
                if report_type == 'daily':
                    sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(report_date)
                    risk_summary = self.warehouse_manager.get_risk_summary_by_date(report_date)
                    alerts = self.warehouse_manager.get_alert_records(limit=10)
                    events = self.warehouse_manager.get_hot_events(limit=5)
                    
                    report_content = {
                        'date': report_date,
                        'executive_summary': f'本交易日市场整体风险水平为{risk_summary.get("avg_risk_score", 0):.2f}，舆情平均得分为{sentiment_summary.get("avg_sentiment_score", 0):.2f}。',
                        'market_overview': {
                            'sentiment': sentiment_summary,
                            'risk': risk_summary
                        },
                        'high_risk_stocks': [a for a in alerts if a['alert_level'] == 'high'][:5],
                        'hot_events': events
                    }
                    
                    title = f'市场分析日报 - {report_date}'
                elif report_type == 'weekly':
                    start_date = (datetime.strptime(report_date, '%Y-%m-%d') - timedelta(days=6)).strftime('%Y-%m-%d')
                    end_date = report_date
                    week_number = get_week_number(datetime.strptime(report_date, '%Y-%m-%d'))
                    
                    sentiment_trend = []
                    risk_trend = []
                    
                    for i in range(7):
                        date = (datetime.strptime(start_date, '%Y-%m-%d') + timedelta(days=i)).strftime('%Y-%m-%d')
                        sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(date)
                        risk_summary = self.warehouse_manager.get_risk_summary_by_date(date)
                        
                        sentiment_trend.append({
                            'date': date,
                            'avg_score': sentiment_summary.get('avg_sentiment_score', 0)
                        })
                        risk_trend.append({
                            'date': date,
                            'avg_score': risk_summary.get('avg_risk_score', 0)
                        })
                    
                    report_content = {
                        'start_date': start_date,
                        'end_date': end_date,
                        'sentiment_trend': sentiment_trend,
                        'risk_trend': risk_trend
                    }
                    
                    title = f'市场分析周报 - {datetime.strptime(report_date, "%Y-%m-%d").year}年第{week_number}周'
                else:
                    return jsonify({'error': '不支持的报告类型'}), 400
                
                # 存储报告
                generated_at = datetime.now().isoformat()
                report_data = {
                    'title': title,
                    'report_type': report_type,
                    'report_date': report_date,
                    'content': report_content,
                    'generated_at': generated_at,
                    'template': template
                }
                
                success = self.warehouse_manager.store_report(report_data)
                if not success:
                    return jsonify({'error': '存储报告失败'}), 500
                
                return jsonify({
                    'success': True,
                    'report': report_data
                })
            except Exception as e:
                self.logger.error(f"生成报告失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/reports/history', methods=['GET'])
        def get_historical_reports():
            try:
                limit = int(request.args.get('limit', 20))
                offset = int(request.args.get('offset', 0))
                
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                reports = self.warehouse_manager.get_historical_reports(limit=limit, offset=offset)
                return jsonify(reports)
            except Exception as e:
                self.logger.error(f"获取历史报告失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/reports/<int:report_id>', methods=['GET'])
        def get_report_by_id(report_id):
            try:
                if not self.warehouse_manager:
                    return jsonify({'error': '数据仓库未初始化'}), 500
                
                report = self.warehouse_manager.get_report_by_id(report_id)
                if not report:
                    return jsonify({'error': '报告不存在'}), 404
                
                return jsonify(report)
            except Exception as e:
                self.logger.error(f"获取报告详情失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        def get_week_number(date):
            """获取日期所在的周数"""
            # 直接使用date对象，不需要转换
            dayNum = date.weekday()
            if dayNum == 0:  # 如果是周一，weekday()返回0
                dayNum = 7
            # 创建新的datetime对象，避免修改原始对象
            adjusted_date = date + timedelta(days=4 - dayNum)
            yearStart = datetime(adjusted_date.year, 1, 1)
            return (adjusted_date - yearStart).days // 7 + 1
        
        @self.app.route('/api/v1/sentiment/analyze', methods=['POST'])
        def analyze_sentiment_v1():
            try:
                data = request.get_json()
                text = data.get('text', '')
                
                if not text:
                    return jsonify({'error': '文本不能为空'}), 400
                    
                if self.sentiment_analyzer:
                    result = self.sentiment_analyzer.analyze_sentiment(text)
                    return jsonify(result)
                else:
                    return jsonify({'error': '情感分析器未初始化'}), 500
                    
            except Exception as e:
                self.logger.error(f"情感分析失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        # 导出报告API
        @self.app.route('/api/reports/export/pdf', methods=['POST'])
        def export_report_pdf():
            try:
                data = request.get_json()
                
                if not self.report_exporter:
                    return jsonify({'error': '报告导出器未初始化'}), 500
                
                # 获取报告数据
                report_data = data.get('report_data')
                if not report_data:
                    # 如果没有提供报告数据，生成当日报告
                    if not self.warehouse_manager:
                        return jsonify({'error': '数据仓库未初始化'}), 500
                    
                    today = datetime.now().strftime('%Y-%m-%d')
                    sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(today)
                    risk_summary = self.warehouse_manager.get_risk_summary_by_date(today)
                    alerts = self.warehouse_manager.get_alert_records(limit=10)
                    events = self.warehouse_manager.get_hot_events(limit=5)
                    
                    report_data = {
                        'title': f'市场分析日报 - {today}',
                        'date': today,
                        'content': {
                            'executive_summary': f'本交易日市场整体风险水平为{risk_summary.get("avg_risk_score", 0):.2f}，舆情平均得分为{sentiment_summary.get("avg_sentiment_score", 0):.2f}。',
                            'market_overview': {
                                'sentiment': sentiment_summary,
                                'risk': risk_summary
                            },
                            'high_risk_stocks': [a for a in alerts if a.get('alert_level') == 'high'][:5],
                            'hot_events': events
                        },
                        'generated_at': datetime.now().isoformat()
                    }
                
                # 生成PDF
                pdf_content = self.report_exporter.export_pdf(report_data)
                
                if pdf_content:
                    # 返回PDF文件
                    return Response(
                        pdf_content,
                        mimetype='application/pdf',
                        headers={
                            'Content-Disposition': f'attachment; filename=report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
                        }
                    )
                else:
                    return jsonify({'error': 'PDF生成失败，请确保已安装reportlab库'}), 500
                    
            except Exception as e:
                self.logger.error(f"导出PDF失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/reports/export/excel', methods=['POST'])
        def export_report_excel():
            try:
                data = request.get_json()
                
                if not self.report_exporter:
                    return jsonify({'error': '报告导出器未初始化'}), 500
                
                # 获取报告数据
                report_data = data.get('report_data')
                if not report_data:
                    # 如果没有提供报告数据，生成当日报告
                    if not self.warehouse_manager:
                        return jsonify({'error': '数据仓库未初始化'}), 500
                    
                    today = datetime.now().strftime('%Y-%m-%d')
                    sentiment_summary = self.warehouse_manager.get_sentiment_summary_by_date(today)
                    risk_summary = self.warehouse_manager.get_risk_summary_by_date(today)
                    alerts = self.warehouse_manager.get_alert_records(limit=10)
                    events = self.warehouse_manager.get_hot_events(limit=5)
                    
                    report_data = {
                        'title': f'市场分析日报 - {today}',
                        'date': today,
                        'content': {
                            'executive_summary': f'本交易日市场整体风险水平为{risk_summary.get("avg_risk_score", 0):.2f}，舆情平均得分为{sentiment_summary.get("avg_sentiment_score", 0):.2f}。',
                            'market_overview': {
                                'sentiment': sentiment_summary,
                                'risk': risk_summary
                            },
                            'high_risk_stocks': [a for a in alerts if a.get('alert_level') == 'high'][:5],
                            'hot_events': events
                        },
                        'generated_at': datetime.now().isoformat()
                    }
                
                # 生成Excel
                excel_content = self.report_exporter.export_excel(report_data)
                
                if excel_content:
                    return Response(
                        excel_content,
                        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                        headers={
                            'Content-Disposition': f'attachment; filename=report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
                        }
                    )
                else:
                    return jsonify({'error': 'Excel生成失败，请确保已安装openpyxl库'}), 500
                    
            except Exception as e:
                self.logger.error(f"导出Excel失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        # HDFS状态API
        @self.app.route('/api/hdfs/status', methods=['GET'])
        def get_hdfs_status():
            try:
                if self.hdfs_client:
                    stats = self.hdfs_client.get_storage_stats()
                    return jsonify({
                        'connected': self.hdfs_client.is_connected(),
                        'mode': self.hdfs_client.get_storage_mode(),
                        'stats': stats
                    })
                else:
                    return jsonify({
                        'connected': False,
                        'mode': 'none',
                        'message': 'HDFS客户端未初始化'
                    })
            except Exception as e:
                self.logger.error(f"获取HDFS状态失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        # 系统状态API
        @self.app.route('/api/system/status', methods=['GET'])
        def get_system_status():
            try:
                status = {
                    'api_server': True,
                    'warehouse': self.warehouse_manager is not None,
                    'sentiment_analyzer': self.sentiment_analyzer is not None,
                    'risk_calculator': self.risk_calculator is not None,
                    'hdfs': self.hdfs_client.is_connected() if self.hdfs_client else False,
                    'hdfs_mode': self.hdfs_client.get_storage_mode() if self.hdfs_client else 'none',
                    'report_exporter': self.report_exporter is not None,
                    'timestamp': datetime.now().isoformat()
                }
                return jsonify(status)
            except Exception as e:
                self.logger.error(f"获取系统状态失败: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
    def start(self):
        self.running = True
        self.logger.info("启动系统协调与API接口模块...")
        
        self.server_thread = threading.Thread(
            target=self.run_server,
            daemon=True
        )
        self.server_thread.start()
        
        self.logger.info(f"API服务器启动成功: http://{self.host}:{self.port}")
        
    def stop(self):
        self.running = False
        self.logger.info("停止系统协调与API接口模块...")
        
    def run_server(self):
        try:
            self.app.run(host=self.host, port=self.port, debug=False, use_reloader=False)
        except Exception as e:
            self.logger.error(f"API服务器运行失败: {str(e)}")
