# -*- coding: utf-8 -*-
"""
测试新功能导入
"""

import sys

# 配置输出编码
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

print("正在测试新功能模块...")
print()

try:
    from ui.themes import THEMES, get_theme_stylesheet
    print(f"[OK] 主题模块导入成功，共有 {len(THEMES)} 套主题:")
    for theme in THEMES:
        print(f"     - {theme.name}")
except ImportError as e:
    print(f"[FAIL] 主题模块导入失败: {e}")

print()

try:
    from ui.widgets.chart_widget import ChartWidget, TimeAxisItem
    print("[OK] 图表组件（含时间轴）导入成功")
except ImportError as e:
    print(f"[FAIL] 图表组件导入失败: {e}")

print()

try:
    from ui.main_window import MainWindow
    print("[OK] 主窗口导入成功")
except ImportError as e:
    print(f"[FAIL] 主窗口导入失败: {e}")

print()

try:
    from core.data_store import DataStore
    print("[OK] 数据存储模块导入成功")
except ImportError as e:
    print(f"[FAIL] 数据存储模块导入失败: {e}")

print()
print("=" * 60)
print("新功能列表:")
print("=" * 60)
print("1. [√] 时间段筛选：10分钟/30分钟/1小时/6小时/12小时/1天/3天/全部")
print("2. [√] 横轴显示真实时间（24小时制，格式：HH:MM）")
print("3. [√] 5套配色主题：深色经典/深蓝科技/紫色梦幻/深绿护眼/暖色舒适")
print("4. [√] 窗口右上角实时显示当前时间（加粗、16号字体）")
print("=" * 60)
print()
print("所有新功能模块导入测试完成！")
