# -*- coding: utf-8 -*-
"""
历史数据管理模块
负责保存和加载历史ping数据
"""

import pickle
import os
from datetime import datetime, timedelta
from pathlib import Path


class HistoryManager:
    """历史数据管理器"""

    def __init__(self, history_file='ping_history.pkl', max_days=7):
        """
        初始化历史数据管理器

        Args:
            history_file: 历史数据文件路径
            max_days: 最大保留天数
        """
        self.history_file = history_file
        self.max_days = max_days

    def save_history(self, data_store):
        """
        保存历史数据

        Args:
            data_store: DataStore对象
        """
        try:
            # 准备保存的数据
            history_data = {
                'save_time': datetime.now(),
                'hosts': {}
            }

            # 遍历所有主机，保存数据
            for host in data_store.get_all_hosts():
                host_data = data_store.get_host_data(host)
                if host_data:
                    # 清理过期数据
                    cutoff_time = datetime.now() - timedelta(days=self.max_days)
                    valid_indices = [
                        i for i, t in enumerate(host_data.timestamps)
                        if t >= cutoff_time
                    ]

                    if valid_indices:
                        history_data['hosts'][host] = {
                            'alias': host_data.alias,
                            'timestamps': [host_data.timestamps[i] for i in valid_indices],
                            'latencies': [host_data.latencies[i] for i in valid_indices],
                        }

            # 保存到文件
            with open(self.history_file, 'wb') as f:
                pickle.dump(history_data, f)

            return True

        except Exception as e:
            print(f"保存历史数据失败: {e}")
            return False

    def load_history(self, data_store):
        """
        加载历史数据

        Args:
            data_store: DataStore对象

        Returns:
            bool: 是否加载成功
        """
        if not os.path.exists(self.history_file):
            return False

        try:
            # 从文件加载
            with open(self.history_file, 'rb') as f:
                history_data = pickle.load(f)

            # 检查数据有效性
            if 'hosts' not in history_data:
                return False

            # 清理过期数据
            cutoff_time = datetime.now() - timedelta(days=self.max_days)

            # 恢复每个主机的数据
            for host, host_info in history_data['hosts'].items():
                # 添加主机到数据存储
                if host not in data_store.get_all_hosts():
                    data_store.add_host(host, host_info.get('alias'))

                # 恢复历史数据
                host_data = data_store.get_host_data(host)
                if host_data:
                    # 筛选有效数据
                    timestamps = host_info.get('timestamps', [])
                    latencies = host_info.get('latencies', [])

                    for timestamp, latency in zip(timestamps, latencies):
                        if timestamp >= cutoff_time:
                            # 直接添加到历史数据
                            host_data.timestamps.append(timestamp)
                            host_data.latencies.append(latency)

            return True

        except Exception as e:
            print(f"加载历史数据失败: {e}")
            return False

    def clear_history(self):
        """清空历史数据"""
        try:
            if os.path.exists(self.history_file):
                os.remove(self.history_file)
            return True
        except Exception as e:
            print(f"清空历史数据失败: {e}")
            return False

    def get_history_size(self):
        """
        获取历史数据文件大小

        Returns:
            int: 文件大小（字节）
        """
        try:
            if os.path.exists(self.history_file):
                return os.path.getsize(self.history_file)
            return 0
        except:
            return 0

    def get_history_info(self):
        """
        获取历史数据信息

        Returns:
            dict: 历史数据信息
        """
        if not os.path.exists(self.history_file):
            return None

        try:
            with open(self.history_file, 'rb') as f:
                history_data = pickle.load(f)

            save_time = history_data.get('save_time', None)
            host_count = len(history_data.get('hosts', {}))

            return {
                'save_time': save_time,
                'host_count': host_count,
                'file_size': self.get_history_size(),
            }
        except:
            return None
