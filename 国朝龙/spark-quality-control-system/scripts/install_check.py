#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import subprocess

def check_dependencies():
    print("检查依赖包...")
    
    required_packages = [
        'flask', 'flask_cors', 'kafka', 'numpy', 'pandas', 
        'plotly', 'yaml', 'requests', 'sklearn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} (未安装)")
            missing_packages.append(package)
            
    if missing_packages:
        print(f"\n缺少依赖包: {', '.join(missing_packages)}")
        print("请运行: pip install -r requirements.txt")
        return False
    else:
        print("\n所有依赖包已安装")
        return True

def create_directories():
    print("\n创建必要的目录...")
    
    directories = [
        'data/social_media',
        'data/news',
        'data/market',
        'data/sentiment_analysis',
        'data/reports',
        'data/alerts',
        'data/warehouse',
        'logs',
        'models'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ {directory}")
        
    print("\n目录创建完成")

def check_kafka():
    print("\n检查Kafka连接...")
    
    try:
        from kafka import KafkaProducer
        producer = KafkaProducer(
            bootstrap_servers='localhost:9092',
            value_serializer=lambda v: str(v).encode('utf-8')
        )
        producer.close()
        print("✓ Kafka连接正常")
        return True
    except Exception as e:
        print(f"✗ Kafka连接失败: {str(e)}")
        print("请确保Kafka服务已启动")
        return False

def main():
    print("=" * 50)
    print("金融市场舆情与投资风险分析系统 - 安装检查")
    print("=" * 50)
    
    deps_ok = check_dependencies()
    create_directories()
    kafka_ok = check_kafka()
    
    print("\n" + "=" * 50)
    if deps_ok and kafka_ok:
        print("✓ 系统环境检查完成，可以启动系统")
        print("运行: python main.py 或 ./start.sh")
    else:
        print("✗ 系统环境检查未通过，请解决上述问题")
    print("=" * 50)

if __name__ == "__main__":
    main()
