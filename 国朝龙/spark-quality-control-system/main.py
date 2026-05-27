#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import logging
from datetime import datetime
import argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# 先解析命令行参数，确定运行模式
parser = argparse.ArgumentParser(description='金融市场舆情与投资风险分析系统')
parser.add_argument('--mode', type=str, choices=['full', 'demo'], default='full',
                    help='启动模式: full(完整版), demo(展示版)')
parser.add_argument('--generate-data', action='store_true',
                    help='生成模拟数据(仅用于demo模式)')

args, _ = parser.parse_known_args()

from config.config_manager import ConfigManager
from api.api_server import APIServer
from sentiment_analysis.sentiment_analyzer import SentimentAnalyzer
from risk_calculation.risk_calculator_new import RiskCalculator
from warehouse.warehouse_manager import WarehouseManager
from visualization.visualization_server import VisualizationServer
from hdfs.hdfs_client import HDFSClient

# 仅在full模式下导入需要kafka的模块
DataCollector = None
DataProcessor = None
RealtimeProcessor = None
if args.mode == 'full':
    from data_collection.data_collector import DataCollector
    from data_preprocessing.data_processor import DataProcessor
    from realtime_processing.realtime_processor import RealtimeProcessor

class FinancialSentimentSystem:
    def __init__(self, mode="full"):
        self.config = ConfigManager()
        self.mode = mode
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        
        self.data_collector = None
        self.data_processor = None
        self.sentiment_analyzer = None
        self.risk_calculator = None
        self.warehouse_manager = None
        self.realtime_processor = None
        self.visualization_server = None
        self.api_server = None
        self.hdfs_client = None
        
    def setup_logging(self):
        log_dir = os.path.join(BASE_DIR, 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f'system_{datetime.now().strftime("%Y%m%d")}.log')
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
    def initialize_modules(self):
        self.logger.info(f"初始化{self.mode}模式系统模块...")
        
        # 初始化HDFS客户端
        self.hdfs_client = HDFSClient(self.config)
        self.logger.info(f"HDFS存储模式: {self.hdfs_client.get_storage_mode()}")
        
        # 根据模式初始化不同模块
        if self.mode == "full":
            self.data_collector = DataCollector(self.config)
            self.data_processor = DataProcessor(self.config)
        
        self.sentiment_analyzer = SentimentAnalyzer(self.config)
        self.risk_calculator = RiskCalculator(self.config)
        self.warehouse_manager = WarehouseManager(self.config)
        
        if self.mode == "full":
            self.realtime_processor = RealtimeProcessor(self.config)
        
        self.visualization_server = VisualizationServer(self.config)
        self.api_server = APIServer(self.config)
        
        # 将warehouse_manager传递给api_server
        self.api_server.set_warehouse_manager(self.warehouse_manager)
        self.api_server.set_sentiment_analyzer(self.sentiment_analyzer)
        self.api_server.set_risk_calculator(self.risk_calculator)
        self.api_server.set_hdfs_client(self.hdfs_client)
        
        self.logger.info("所有模块初始化完成")
        
    def start(self):
        self.logger.info(f"启动{self.mode}模式金融市场舆情与投资风险分析系统...")
        
        try:
            self.initialize_modules()
            
            # 根据模式启动不同模块
            if self.mode == "full":
                self.data_collector.start()
                self.data_processor.start()
            
            self.sentiment_analyzer.start()
            self.risk_calculator.start()
            self.warehouse_manager.start()
            
            if self.mode == "full":
                self.realtime_processor.start()
            
            self.visualization_server.start()
            self.api_server.start()
            
            self.logger.info(f"{self.mode}模式系统启动成功")
            
        except Exception as e:
            self.logger.error(f"系统启动失败: {str(e)}")
            self.stop()
            sys.exit(1)
            
    def stop(self):
        self.logger.info("停止系统...")
        
        if self.api_server:
            self.api_server.stop()
        if self.visualization_server:
            self.visualization_server.stop()
        if self.mode == "full" and self.realtime_processor:
            self.realtime_processor.stop()
        if self.warehouse_manager:
            self.warehouse_manager.stop()
        if self.risk_calculator:
            self.risk_calculator.stop()
        if self.sentiment_analyzer:
            self.sentiment_analyzer.stop()
        if self.mode == "full" and self.data_processor:
            self.data_processor.stop()
        if self.mode == "full" and self.data_collector:
            self.data_collector.stop()
        
        self.logger.info("系统已停止")

def main():
    # 重新解析完整的命令行参数
    args = parser.parse_args()
    
    if args.mode == 'demo' and args.generate_data:
        # 生成模拟数据
        from scripts.generate_sample_data import generate_sample_data
        generate_sample_data(use_mysql=False)
    
    system = FinancialSentimentSystem(mode=args.mode)
    
    try:
        system.start()
        
        while True:
            import time
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n接收到停止信号...")
        system.stop()
    except Exception as e:
        print(f"系统错误: {str(e)}")
        system.stop()
        sys.exit(1)

if __name__ == "__main__":
    main()
