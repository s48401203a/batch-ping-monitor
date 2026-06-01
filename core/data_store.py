# -*- coding: utf-8 -*-
"""
数据存储模块
使用deque存储历史ping数据，自动限制数据量
"""

from collections import deque
from datetime import datetime
import threading


class HostData:
    """单个主机的数据存储"""

    def __init__(self, host, max_points=1000):
        """
        初始化主机数据

        Args:
            host: 主机IP或域名
            max_points: 最大保留数据点数量
        """
        self.host = host
        self.alias = host  # 别名，默认为主机名
        self.max_points = max_points

        # 历史数据（时间戳，延迟）
        self.timestamps = deque(maxlen=max_points)
        self.latencies = deque(maxlen=max_points)

        # 统计数据
        self.current_latency = 0.0
        self.min_latency = float('inf')
        self.max_latency = 0.0
        self.avg_latency = 0.0
        self.total_packets = 0
        self.lost_packets = 0
        self.packet_loss_rate = 0.0
        self.status = 'unknown'  # unknown, online, offline, timeout
        self.ttl = 0

        self.lock = threading.Lock()

    def add_data_point(self, latency, status, ttl):
        """
        添加新的数据点

        Args:
            latency: 延迟（毫秒），-1表示超时
            status: 状态（success, timeout, error）
            ttl: TTL值
        """
        with self.lock:
            timestamp = datetime.now()
            self.timestamps.append(timestamp)
            self.latencies.append(latency if latency >= 0 else None)

            self.total_packets += 1
            self.ttl = ttl

            if status == 'success' and latency >= 0:
                self.current_latency = latency
                self.status = 'online'

                # 更新统计
                if latency < self.min_latency:
                    self.min_latency = latency
                if latency > self.max_latency:
                    self.max_latency = latency

                # 计算平均延迟（仅成功的包）
                valid_latencies = [l for l in self.latencies if l is not None]
                if valid_latencies:
                    self.avg_latency = sum(valid_latencies) / len(valid_latencies)
            else:
                self.current_latency = -1
                self.status = 'offline' if status == 'timeout' else 'error'
                self.lost_packets += 1

            # 更新丢包率
            self.packet_loss_rate = (self.lost_packets / self.total_packets) * 100

    def get_chart_data(self):
        """
        获取图表数据

        Returns:
            (timestamps, latencies): Unix时间戳列表和延迟列表
        """
        with self.lock:
            if not self.timestamps:
                return [], []

            # 转换为Unix时间戳（秒）
            unix_timestamps = [t.timestamp() for t in self.timestamps]

            # 将None替换为0以便绘图
            display_latencies = [l if l is not None else 0 for l in self.latencies]

            return unix_timestamps, display_latencies

    def get_stats(self):
        """
        获取统计信息

        Returns:
            dict: 统计信息字典
        """
        with self.lock:
            return {
                'host': self.host,
                'alias': self.alias,
                'current_latency': self.current_latency,
                'min_latency': self.min_latency if self.min_latency != float('inf') else 0,
                'max_latency': self.max_latency,
                'avg_latency': self.avg_latency,
                'packet_loss_rate': self.packet_loss_rate,
                'status': self.status,
                'ttl': self.ttl,
                'total_packets': self.total_packets,
                'lost_packets': self.lost_packets
            }


class DataStore:
    """数据存储管理器"""

    def __init__(self, max_points=1000):
        """
        初始化数据存储

        Args:
            max_points: 每个主机最大保留数据点数量
        """
        self.max_points = max_points
        self.hosts_data = {}  # {host: HostData}
        self.lock = threading.Lock()

    def add_host(self, host, alias=None):
        """
        添加主机

        Args:
            host: 主机IP或域名
            alias: 主机别名
        """
        with self.lock:
            if host not in self.hosts_data:
                host_data = HostData(host, self.max_points)
                if alias:
                    host_data.alias = alias
                self.hosts_data[host] = host_data

    def remove_host(self, host):
        """
        移除主机

        Args:
            host: 主机IP或域名
        """
        with self.lock:
            if host in self.hosts_data:
                del self.hosts_data[host]

    def update_data(self, host, latency, status, ttl):
        """
        更新主机数据

        Args:
            host: 主机IP或域名
            latency: 延迟（毫秒）
            status: 状态
            ttl: TTL值
        """
        with self.lock:
            if host in self.hosts_data:
                self.hosts_data[host].add_data_point(latency, status, ttl)

    def get_host_data(self, host):
        """
        获取主机数据对象

        Args:
            host: 主机IP或域名

        Returns:
            HostData: 主机数据对象
        """
        with self.lock:
            return self.hosts_data.get(host)

    def get_all_hosts(self):
        """
        获取所有主机列表

        Returns:
            list: 主机IP/域名列表
        """
        with self.lock:
            return list(self.hosts_data.keys())

    def get_all_stats(self):
        """
        获取所有主机的统计信息

        Returns:
            list: 统计信息列表
        """
        with self.lock:
            return [host_data.get_stats() for host_data in self.hosts_data.values()]

    def clear(self):
        """清空所有数据"""
        with self.lock:
            self.hosts_data.clear()
