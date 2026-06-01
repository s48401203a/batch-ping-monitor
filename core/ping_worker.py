# -*- coding: utf-8 -*-
"""
Ping工作线程模块
使用QThread异步执行ping操作，避免阻塞UI
"""

import time
from PyQt5.QtCore import QThread, pyqtSignal
from ping3 import ping


class PingWorker(QThread):
    """
    Ping工作线程
    在后台持续ping指定主机，并通过信号发送结果
    """
    # 信号：发送ping结果 (host, latency_ms, status, ttl)
    ping_result = pyqtSignal(str, float, str, int)

    def __init__(self, host, interval=1.0, timeout=3.0, parent=None):
        """
        初始化Ping工作线程

        Args:
            host: 目标主机IP或域名
            interval: ping间隔时间（秒）
            timeout: 超时时间（秒）
            parent: 父对象
        """
        super().__init__(parent)
        self.host = host
        self.interval = interval
        self.timeout = timeout
        self._running = False

    def run(self):
        """线程主循环，持续执行ping操作"""
        self._running = True

        while self._running:
            try:
                # 执行ping操作
                latency = ping(self.host, timeout=self.timeout, unit='ms')

                if latency is None:
                    # ping失败（超时或不可达）
                    self.ping_result.emit(self.host, -1.0, 'timeout', 0)
                elif latency is False:
                    # ping错误
                    self.ping_result.emit(self.host, -1.0, 'error', 0)
                else:
                    # ping成功
                    # ping3库默认返回的是秒，已设置unit='ms'返回毫秒
                    ttl = 64  # ping3不直接返回TTL，使用默认值
                    self.ping_result.emit(self.host, latency, 'success', ttl)

            except Exception as e:
                # 异常处理
                self.ping_result.emit(self.host, -1.0, 'error', 0)

            # 等待指定间隔
            time.sleep(self.interval)

    def stop(self):
        """停止线程"""
        self._running = False
        self.wait()  # 等待线程结束
