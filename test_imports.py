# -*- coding: utf-8 -*-
"""
测试依赖导入
"""

import sys

# 配置输出编码为UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

print("正在测试依赖库...")

try:
    import PyQt5
    print("[OK] PyQt5 导入成功")
except ImportError as e:
    print(f"[FAIL] PyQt5 导入失败: {e}")

try:
    import pyqtgraph
    print("[OK] pyqtgraph 导入成功")
except ImportError as e:
    print(f"[FAIL] pyqtgraph 导入失败: {e}")

try:
    import ping3
    print("[OK] ping3 导入成功")
except ImportError as e:
    print(f"[FAIL] ping3 导入失败: {e}")

print("\n正在测试项目模块...")

try:
    from core.ping_worker import PingWorker
    print("[OK] PingWorker 导入成功")
except ImportError as e:
    print(f"[FAIL] PingWorker 导入失败: {e}")

try:
    from core.data_store import DataStore
    print("[OK] DataStore 导入成功")
except ImportError as e:
    print(f"[FAIL] DataStore 导入失败: {e}")

try:
    from core.host_manager import HostManager
    print("[OK] HostManager 导入成功")
except ImportError as e:
    print(f"[FAIL] HostManager 导入失败: {e}")

try:
    from ui.widgets.chart_widget import ChartWidget
    print("[OK] ChartWidget 导入成功")
except ImportError as e:
    print(f"[FAIL] ChartWidget 导入失败: {e}")

try:
    from ui.widgets.host_table_widget import HostTableWidget
    print("[OK] HostTableWidget 导入成功")
except ImportError as e:
    print(f"[FAIL] HostTableWidget 导入失败: {e}")

try:
    from ui.main_window import MainWindow
    print("[OK] MainWindow 导入成功")
except ImportError as e:
    print(f"[FAIL] MainWindow 导入失败: {e}")

print("\n所有测试完成！")
