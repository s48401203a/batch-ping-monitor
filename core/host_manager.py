# -*- coding: utf-8 -*-
"""
主机管理模块
管理主机配置的保存和加载
"""

import json
import os


class HostManager:
    """主机配置管理器"""

    def __init__(self, config_file='hosts_config.json'):
        """
        初始化主机管理器

        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.hosts = []  # [{host: str, alias: str, checked: bool}]

    def add_host(self, host, alias=None, checked=True):
        """
        添加主机

        Args:
            host: 主机IP或域名
            alias: 主机别名
            checked: 是否勾选（默认True）

        Returns:
            bool: 是否添加成功
        """
        # 检查是否已存在
        if any(h['host'] == host for h in self.hosts):
            return False

        self.hosts.append({
            'host': host,
            'alias': alias if alias else host,
            'checked': checked
        })
        return True

    def remove_host(self, host):
        """
        移除主机

        Args:
            host: 主机IP或域名

        Returns:
            bool: 是否移除成功
        """
        original_len = len(self.hosts)
        self.hosts = [h for h in self.hosts if h['host'] != host]
        return len(self.hosts) < original_len

    def get_all_hosts(self):
        """
        获取所有主机

        Returns:
            list: 主机列表
        """
        return self.hosts.copy()

    def import_from_file(self, file_path):
        """
        从文件导入主机列表

        Args:
            file_path: 文件路径（txt或csv）

        Returns:
            int: 成功导入的主机数量
        """
        count = 0
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue

                    # 支持格式：IP 或 IP,别名
                    parts = [p.strip() for p in line.replace(',', ' ').split()]
                    if parts:
                        host = parts[0]
                        alias = parts[1] if len(parts) > 1 else None
                        if self.add_host(host, alias):
                            count += 1
        except Exception as e:
            print(f"导入文件失败: {e}")

        return count

    def export_to_file(self, file_path):
        """
        导出主机列表到文件

        Args:
            file_path: 文件路径

        Returns:
            bool: 是否导出成功
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                for host_info in self.hosts:
                    host = host_info['host']
                    alias = host_info['alias']
                    if alias and alias != host:
                        f.write(f"{host},{alias}\n")
                    else:
                        f.write(f"{host}\n")
            return True
        except Exception as e:
            print(f"导出文件失败: {e}")
            return False

    def save_config(self):
        """
        保存配置到文件

        Returns:
            bool: 是否保存成功
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump({'hosts': self.hosts}, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False

    def load_config(self):
        """
        从文件加载配置

        Returns:
            bool: 是否加载成功
        """
        if not os.path.exists(self.config_file):
            return False

        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.hosts = data.get('hosts', [])
            return True
        except Exception as e:
            print(f"加载配置失败: {e}")
            return False

    def clear(self):
        """清空所有主机"""
        self.hosts.clear()
