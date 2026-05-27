#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HDFS客户端模块 - 提供与Hadoop HDFS的交互功能
"""

import logging
import os
import json
from datetime import datetime
from typing import Optional, List, Dict, Any

class HDFSClient:
    """HDFS客户端，支持真实HDFS和本地文件系统降级模式"""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.connected = False
        self.use_local_fallback = False
        
        # HDFS配置
        self.namenode = self.config.get('hdfs.namenode', 'localhost:9000')
        self.base_path = self.config.get('hdfs.base_path', '/financial_sentiment')
        self.raw_data_path = self.config.get('hdfs.raw_data_path', '/financial_sentiment/raw')
        self.processed_data_path = self.config.get('hdfs.processed_data_path', '/financial_sentiment/processed')
        self.warehouse_path = self.config.get('hdfs.warehouse_path', '/financial_sentiment/warehouse')
        
        # 本地降级路径
        self.local_base_path = os.path.join('data', 'hdfs_local')
        
        # 尝试连接HDFS
        self._connect()
        
    def _connect(self):
        """连接到HDFS集群"""
        try:
            # 尝试导入hdfs库
            from hdfs import InsecureClient
            
            hdfs_url = f"http://{self.namenode.replace(':9000', ':9870')}"
            self.client = InsecureClient(hdfs_url, user='hadoop')
            
            # 测试连接
            self.client.status('/')
            self.connected = True
            self.use_local_fallback = False
            self.logger.info(f"成功连接到HDFS: {hdfs_url}")
            
            # 创建必要的目录
            self._ensure_directories()
            
        except ImportError:
            self.logger.warning("hdfs库未安装，使用本地文件系统降级模式")
            self._setup_local_fallback()
        except Exception as e:
            self.logger.warning(f"HDFS连接失败: {str(e)}，使用本地文件系统降级模式")
            self._setup_local_fallback()
            
    def _setup_local_fallback(self):
        """设置本地文件系统降级模式"""
        self.use_local_fallback = True
        self.connected = True
        
        # 创建本地目录结构
        local_dirs = [
            os.path.join(self.local_base_path, 'raw', 'social_media'),
            os.path.join(self.local_base_path, 'raw', 'news'),
            os.path.join(self.local_base_path, 'raw', 'market'),
            os.path.join(self.local_base_path, 'processed', 'sentiment'),
            os.path.join(self.local_base_path, 'processed', 'risk'),
            os.path.join(self.local_base_path, 'warehouse', 'reports'),
        ]
        
        for dir_path in local_dirs:
            os.makedirs(dir_path, exist_ok=True)
            
        self.logger.info(f"本地降级模式已启用，数据存储路径: {self.local_base_path}")
        
    def _ensure_directories(self):
        """确保HDFS目录存在"""
        if self.use_local_fallback:
            return
            
        try:
            dirs = [
                self.base_path,
                self.raw_data_path,
                f"{self.raw_data_path}/social_media",
                f"{self.raw_data_path}/news",
                f"{self.raw_data_path}/market",
                self.processed_data_path,
                f"{self.processed_data_path}/sentiment",
                f"{self.processed_data_path}/risk",
                self.warehouse_path,
                f"{self.warehouse_path}/reports",
            ]
            
            for dir_path in dirs:
                try:
                    self.client.makedirs(dir_path)
                except:
                    pass  # 目录可能已存在
                    
            self.logger.info("HDFS目录结构创建完成")
        except Exception as e:
            self.logger.error(f"创建HDFS目录失败: {str(e)}")
            
    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self.connected
        
    def get_storage_mode(self) -> str:
        """获取当前存储模式"""
        return "local" if self.use_local_fallback else "hdfs"

    def write_file(self, hdfs_path: str, data: Any, overwrite: bool = True) -> bool:
        """写入文件到HDFS或本地"""
        try:
            if isinstance(data, dict) or isinstance(data, list):
                content = json.dumps(data, ensure_ascii=False, indent=2)
            else:
                content = str(data)
                
            if self.use_local_fallback:
                # 本地文件系统
                local_path = os.path.join(self.local_base_path, hdfs_path.lstrip('/'))
                os.makedirs(os.path.dirname(local_path), exist_ok=True)
                
                with open(local_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                    
                self.logger.debug(f"数据已写入本地: {local_path}")
            else:
                # HDFS
                full_path = f"{self.base_path}/{hdfs_path.lstrip('/')}"
                self.client.write(full_path, content.encode('utf-8'), overwrite=overwrite)
                self.logger.debug(f"数据已写入HDFS: {full_path}")
                
            return True
        except Exception as e:
            self.logger.error(f"写入文件失败: {str(e)}")
            return False
            
    def read_file(self, hdfs_path: str) -> Optional[str]:
        """从HDFS或本地读取文件"""
        try:
            if self.use_local_fallback:
                local_path = os.path.join(self.local_base_path, hdfs_path.lstrip('/'))
                
                if not os.path.exists(local_path):
                    return None
                    
                with open(local_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                full_path = f"{self.base_path}/{hdfs_path.lstrip('/')}"
                with self.client.read(full_path, encoding='utf-8') as reader:
                    return reader.read()
        except Exception as e:
            self.logger.error(f"读取文件失败: {str(e)}")
            return None
            
    def read_json(self, hdfs_path: str) -> Optional[Dict]:
        """读取JSON文件"""
        content = self.read_file(hdfs_path)
        if content:
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                self.logger.error(f"JSON解析失败: {hdfs_path}")
        return None
        
    def list_files(self, hdfs_path: str) -> List[str]:
        """列出目录下的文件"""
        try:
            if self.use_local_fallback:
                local_path = os.path.join(self.local_base_path, hdfs_path.lstrip('/'))
                
                if not os.path.exists(local_path):
                    return []
                    
                return os.listdir(local_path)
            else:
                full_path = f"{self.base_path}/{hdfs_path.lstrip('/')}"
                return self.client.list(full_path)
        except Exception as e:
            self.logger.error(f"列出文件失败: {str(e)}")
            return []
            
    def delete_file(self, hdfs_path: str) -> bool:
        """删除文件"""
        try:
            if self.use_local_fallback:
                local_path = os.path.join(self.local_base_path, hdfs_path.lstrip('/'))
                
                if os.path.exists(local_path):
                    os.remove(local_path)
                    
                return True
            else:
                full_path = f"{self.base_path}/{hdfs_path.lstrip('/')}"
                self.client.delete(full_path)
                return True
        except Exception as e:
            self.logger.error(f"删除文件失败: {str(e)}")
            return False
            
    def file_exists(self, hdfs_path: str) -> bool:
        """检查文件是否存在"""
        try:
            if self.use_local_fallback:
                local_path = os.path.join(self.local_base_path, hdfs_path.lstrip('/'))
                return os.path.exists(local_path)
            else:
                full_path = f"{self.base_path}/{hdfs_path.lstrip('/')}"
                return self.client.status(full_path, strict=False) is not None
        except:
            return False
            
    def store_raw_data(self, data_type: str, data: Dict, timestamp: str = None) -> bool:
        """存储原始数据到HDFS"""
        if timestamp is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
        path = f"raw/{data_type}/{timestamp}.json"
        return self.write_file(path, data)
        
    def store_processed_data(self, data_type: str, data: Dict, timestamp: str = None) -> bool:
        """存储处理后的数据到HDFS"""
        if timestamp is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
        path = f"processed/{data_type}/{timestamp}.json"
        return self.write_file(path, data)
        
    def store_report(self, report_data: Dict, report_id: str = None) -> bool:
        """存储报告到HDFS"""
        if report_id is None:
            report_id = datetime.now().strftime('%Y%m%d_%H%M%S')
            
        path = f"warehouse/reports/report_{report_id}.json"
        return self.write_file(path, report_data)
        
    def get_storage_stats(self) -> Dict:
        """获取存储统计信息"""
        stats = {
            'mode': self.get_storage_mode(),
            'connected': self.connected,
            'base_path': self.local_base_path if self.use_local_fallback else self.base_path,
        }
        
        try:
            if self.use_local_fallback:
                # 统计本地文件
                total_files = 0
                total_size = 0
                
                for root, dirs, files in os.walk(self.local_base_path):
                    total_files += len(files)
                    for f in files:
                        total_size += os.path.getsize(os.path.join(root, f))
                        
                stats['total_files'] = total_files
                stats['total_size_mb'] = round(total_size / (1024 * 1024), 2)
            else:
                # HDFS统计
                status = self.client.status(self.base_path)
                stats['hdfs_status'] = status
        except Exception as e:
            stats['error'] = str(e)
            
        return stats


# 创建__init__.py
