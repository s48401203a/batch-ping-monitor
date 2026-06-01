# -*- coding: utf-8 -*-
"""
实时图表组件
使用pyqtgraph绘制延迟曲线图
"""

import pyqtgraph as pg
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QColor
from datetime import datetime
import time
import numpy as np
from scipy.interpolate import PchipInterpolator

# 启用全局抗锯齿，使曲线平滑
pg.setConfigOptions(antialias=True)


class TimeAxisItem(pg.AxisItem):
    """自定义时间轴，显示24小时制时间"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def tickStrings(self, values, scale, spacing):
        """将时间戳转换为24小时制时间字符串"""
        strings = []
        for v in values:
            try:
                # 将Unix时间戳转换为本地时间
                dt = datetime.fromtimestamp(v)
                strings.append(dt.strftime('%H:%M'))
            except:
                strings.append('')
        return strings


class ChartWidget(pg.PlotWidget):
    """实时延迟图表组件"""

    # 信号：图例被点击，发送(host, is_visible)
    legend_clicked = pyqtSignal(str, bool)

    # 预定义颜色列表
    COLORS = [
        '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
        '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf',
        '#aec7e8', '#ffbb78', '#98df8a', '#ff9896', '#c5b0d5',
    ]

    def __init__(self, parent=None):
        """初始化图表组件"""
        # 使用自定义时间轴
        axis = TimeAxisItem(orientation='bottom')
        super().__init__(parent, axisItems={'bottom': axis})

        # 配置图表样式
        self.setBackground('#1e1e1e')  # 深色背景
        self.setLabel('left', '延迟 (ms)', color='#cccccc', size='13pt')
        self.setLabel('bottom', '时间', color='#cccccc', size='13pt')
        self.setTitle('实时Ping延迟监控', color='#ffffff', size='16pt')
        self.showGrid(x=True, y=True, alpha=0.3)
        self.setMouseEnabled(x=True, y=True)
        self.enableAutoRange()

        # 不使用内置图例，改用外部图例按钮

        # 存储每个主机的曲线
        self.curves = {}  # {host: PlotDataItem}
        self.curve_visible = {}  # {host: bool} 记录曲线是否可见
        self.color_index = 0

        # 时间筛选范围（秒）
        self.time_range = None  # None表示显示所有数据

        # 每个数据段之间插入的点数（越大越平滑）
        self.interpolation_points = 15

    def smooth_data(self, times, latencies):
        """
        使用 PCHIP 样条插值生成平滑曲线（不会过冲）

        Args:
            times: 时间戳列表
            latencies: 延迟列表

        Returns:
            tuple: (平滑后的时间列表, 平滑后的延迟列表)
        """
        n = len(times)
        if n < 3:
            return times, latencies

        try:
            # 转换为 numpy 数组
            t_arr = np.array(times, dtype=np.float64)
            l_arr = np.array(latencies, dtype=np.float64)

            # 移除重复的时间戳（保留最后一个值）
            _, unique_idx = np.unique(t_arr, return_index=True)
            unique_idx = np.sort(unique_idx)
            t_arr = t_arr[unique_idx]
            l_arr = l_arr[unique_idx]

            n = len(t_arr)
            if n < 3:
                return times, latencies

            # 轻微平滑预处理（减少噪声，窗口=3）
            if n > 5:
                kernel = np.array([0.2, 0.6, 0.2])
                l_arr = np.convolve(l_arr, kernel, mode='same')
                # 修正边界
                l_arr[0] = latencies[unique_idx[0]]
                l_arr[-1] = latencies[unique_idx[-1]]

            # 根据数据量决定插值倍数（增大倍数使曲线更平滑）
            if n > 2000:
                multiplier = 4
            elif n > 500:
                multiplier = 6
            else:
                multiplier = 10

            # 生成平滑的时间点
            num_points = n * multiplier
            t_smooth = np.linspace(t_arr[0], t_arr[-1], num_points)

            # 使用 PCHIP 插值（保形插值，不会过冲）
            interpolator = PchipInterpolator(t_arr, l_arr)
            l_smooth = interpolator(t_smooth)

            # 确保延迟值不为负
            l_smooth = np.maximum(l_smooth, 0)

            return t_smooth.tolist(), l_smooth.tolist()

        except Exception:
            # 如果插值失败，返回原始数据
            return times, latencies

    def add_host(self, host, alias=None):
        """
        添加主机曲线

        Args:
            host: 主机IP或域名
            alias: 主机别名

        Returns:
            str: 分配给该主机的颜色代码
        """
        if host not in self.curves:
            # 获取颜色
            color = self.COLORS[self.color_index % len(self.COLORS)]
            self.color_index += 1

            # 创建曲线（增加线条宽度，不显示数据点符号）
            pen = pg.mkPen(color=color, width=3)
            label = alias if alias else host
            # 不添加name参数，因为我们使用外部图例
            curve = self.plot([], [], pen=pen, symbol=None)

            # 启用裁剪视图提高性能（不影响平滑效果）
            curve.setClipToView(True)

            self.curves[host] = curve
            self.curve_visible[host] = True

            return color

        # 如果主机已存在，返回现有颜色
        for i, (h, _) in enumerate(self.curves.items()):
            if h == host:
                return self.COLORS[i % len(self.COLORS)]
        return self.COLORS[0]

    def remove_host(self, host):
        """
        移除主机曲线

        Args:
            host: 主机IP或域名
        """
        if host in self.curves:
            self.removeItem(self.curves[host])
            del self.curves[host]

    def update_data(self, host, times, latencies):
        """
        更新主机数据

        Args:
            host: 主机IP或域名
            times: 时间戳列表（Unix时间戳）
            latencies: 延迟列表（毫秒）
        """
        if host in self.curves:
            display_times = times
            display_latencies = latencies

            # 如果设置了时间范围，进行筛选
            if self.time_range is not None and len(times) > 0:
                current_time = time.time()
                cutoff_time = current_time - self.time_range

                # 筛选在时间范围内的数据
                filtered_times = []
                filtered_latencies = []
                for t, lat in zip(times, latencies):
                    if t >= cutoff_time:
                        filtered_times.append(t)
                        filtered_latencies.append(lat)

                display_times = filtered_times
                display_latencies = filtered_latencies

            # 应用 PCHIP 样条插值平滑
            smooth_times, smooth_latencies = self.smooth_data(display_times, display_latencies)
            self.curves[host].setData(smooth_times, smooth_latencies)

            # 实时更新X轴范围，让图表随时间滚动
            if self.time_range is not None:
                current_time = time.time()
                self.setXRange(current_time - self.time_range, current_time, padding=0)

    def set_time_range(self, seconds):
        """
        设置时间筛选范围

        Args:
            seconds: 时间范围（秒），None表示显示所有数据
        """
        self.time_range = seconds

        # 如果设置了时间范围，调整X轴范围
        if seconds is not None:
            current_time = time.time()
            self.setXRange(current_time - seconds, current_time, padding=0)
        else:
            self.enableAutoRange()

    def clear_all(self):
        """清空所有曲线"""
        for curve in self.curves.values():
            self.removeItem(curve)
        self.curves.clear()
        self.color_index = 0

    def show_curve(self, host):
        """
        显示曲线

        Args:
            host: 主机IP或域名
        """
        if host not in self.curves:
            return

        self.curve_visible[host] = True
        curve = self.curves[host]
        curve.show()

    def hide_curve(self, host):
        """
        隐藏曲线

        Args:
            host: 主机IP或域名
        """
        if host not in self.curves:
            return

        self.curve_visible[host] = False
        curve = self.curves[host]
        curve.hide()

    def apply_theme(self, theme_colors):
        """
        应用主题颜色

        Args:
            theme_colors: 主题颜色字典
        """
        self.setBackground(theme_colors['chart_bg'])
        self.getAxis('left').setTextPen(theme_colors['text'])
        self.getAxis('bottom').setTextPen(theme_colors['text'])
        self.setTitle('实时Ping延迟监控', color=theme_colors['title'])
