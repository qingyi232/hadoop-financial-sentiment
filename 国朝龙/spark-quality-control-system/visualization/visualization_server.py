#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import threading
import time
import json
import os
from datetime import datetime
from flask import Flask, render_template, jsonify, request

# 可选依赖，用于图表生成
try:
    import plotly.graph_objs as go
    import plotly.utils
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

class VisualizationServer:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        self.host = self.config.get('visualization.host', '0.0.0.0')
        self.port = self.config.get('visualization.port', 8080)
        
        self.app = Flask(__name__, 
                        template_folder='../templates',
                        static_folder='../static')
        
        self.setup_routes()
        
    def setup_routes(self):
        @self.app.route('/')
        def index():
            return render_template('index.html')
            
        @self.app.route('/dashboard')
        def dashboard():
            return render_template('dashboard.html')
            
        @self.app.route('/sentiment')
        def sentiment():
            return render_template('sentiment.html')
            
        @self.app.route('/risk')
        def risk():
            return render_template('risk.html')
            
        @self.app.route('/alerts')
        def alerts():
            return render_template('alerts.html')
            
        @self.app.route('/reports')
        def reports():
            return render_template('reports_new.html')
            
        @self.app.route('/reports-old')
        def reports_old():
            return render_template('reports.html')
            
        @self.app.route('/events')
        def events():
            return render_template('events.html')
        
    def start(self):
        self.running = True
        self.logger.info("启动可视化与前端展示模块...")
        
        self.server_thread = threading.Thread(
            target=self.run_server,
            daemon=True
        )
        self.server_thread.start()
        
        self.logger.info(f"可视化服务器启动成功: http://{self.host}:{self.port}")
        
    def stop(self):
        self.running = False
        self.logger.info("停止可视化与前端展示模块...")
        
    def run_server(self):
        try:
            self.app.run(host=self.host, port=self.port, debug=False, use_reloader=False)
        except Exception as e:
            self.logger.error(f"可视化服务器运行失败: {str(e)}")
